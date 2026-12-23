"""hooks/pi-gate.js lets a command through only when external-action-gate.sh is silent.

Runs the real extension and the real script under node with a stand-in for Pi's API.
"""
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
DRIVER = """
import gate from "./index.mjs";
const { event, hasUI, answer } = JSON.parse(process.argv[2]);
let handler, asked = null;
gate({ on: (name, fn) => { if (name === "tool_call") handler = fn; } });
const ui = { confirm: async (title, message) => { asked = { title, message }; return answer; } };
let result;
try { result = (await handler(event, { hasUI, ui })) ?? null; } catch (e) { result = { threw: String(e) }; }
console.log(JSON.stringify({ result, asked }));
"""


@pytest.fixture
def gate(tmp_path: Path) -> Path:
    if shutil.which("node") is None and not os.environ.get("CI"):
        pytest.skip("node is not installed")
    _ = shutil.copy(HOOKS / "pi-gate.js", tmp_path / "index.mjs")
    _ = shutil.copy(HOOKS / "external-action-gate.sh", tmp_path)
    _ = (tmp_path / "driver.mjs").write_text(DRIVER)
    return tmp_path


def call(gate: Path, command: object, *, ui: bool = True, answer: object = False, tool: str = "bash", path: str | None = None):
    event = {"toolName": tool, "input": {"command": command}}
    node = shutil.which("node")
    assert node
    done = subprocess.run(
        [node, "driver.mjs", json.dumps({"event": event, "hasUI": ui, "answer": answer})],
        cwd=gate,
        env={**os.environ, "PATH": path if path is not None else os.environ["PATH"]},
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert done.returncode == 0, done.stderr
    out = json.loads(done.stdout)
    return out["result"], out["asked"]


def stops(result: object) -> bool:
    """Pi stops the call on block: true, and when the handler throws."""
    return isinstance(result, dict) and (result.get("block") is True or "threw" in result)


def test_an_ordinary_command_runs_unasked(gate: Path):
    assert call(gate, "git status") == (None, None)


def test_other_tools_are_left_alone(gate: Path):
    assert call(gate, "git push", tool="read") == (None, None)


@pytest.mark.parametrize("command", ["git push", "git -C x push", "gh pr create", "npm publish"])
def test_an_external_action_asks_and_the_answer_decides(gate: Path, command: str):
    result, asked = call(gate, command, answer=True)
    assert result is None and asked["message"] == command and "external-action-gate" in asked["title"]
    for no in (False, None):
        result, asked = call(gate, command, answer=no)
        assert asked and stops(result), f"answer {no!r}"


def test_without_a_ui_it_blocks(gate: Path):
    result, asked = call(gate, "git push", ui=False, answer=True)
    assert stops(result) and asked is None


def test_a_missing_script_blocks_everything(gate: Path):
    (gate / "external-action-gate.sh").unlink()
    result, asked = call(gate, "git status", answer=True)
    assert stops(result) and asked is None


@pytest.mark.parametrize(
    "body",
    ["exit 1", "echo oops", "echo '{}'", "kill -9 $$", """echo '{"hookSpecificOutput":{"permissionDecision":"allow"}}'"""],
)
def test_a_script_that_misbehaves_blocks(gate: Path, body: str):
    _ = (gate / "external-action-gate.sh").write_text(f"{body}\nexit 0\n")
    result, asked = call(gate, "git status", answer=True)
    assert stops(result) and asked is None


def test_an_empty_or_cut_off_script_blocks(gate: Path):
    script = gate / "external-action-gate.sh"
    whole = script.read_text()
    for text in ("", whole[: len(whole) // 2]):
        _ = script.write_text(text)
        result, asked = call(gate, "git push", answer=True)
        assert stops(result) and asked is None


def test_a_script_that_hangs_blocks(gate: Path):
    extension = gate / "index.mjs"
    text = extension.read_text()
    assert "TIMEOUT_MS = 10_000" in text
    _ = extension.write_text(text.replace("TIMEOUT_MS = 10_000", "TIMEOUT_MS = 300"))
    _ = (gate / "external-action-gate.sh").write_text("trap '' TERM\nfor i in {1..100}; do sleep 0.2; done\nexit 0\n")
    start = time.monotonic()
    assert stops(call(gate, "git status", answer=True)[0])
    assert time.monotonic() - start < 15, "a script that ignores TERM held the call"


def test_without_jq_every_command_asks(gate: Path, tmp_path: Path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    bash = shutil.which("bash")
    assert bash
    (bin_dir / "bash").symlink_to(bash)
    result, asked = call(gate, "git status", path=str(bin_dir))
    assert stops(result) and "jq missing" in asked["title"]


def test_without_bash_it_blocks(gate: Path, tmp_path: Path):
    empty = tmp_path / "empty"
    empty.mkdir()
    assert stops(call(gate, "git status", answer=True, path=str(empty))[0])


def test_a_command_that_is_not_text_asks(gate: Path):
    result, asked = call(gate, None)
    assert stops(result) and asked


def test_the_dialog_shows_no_control_characters(gate: Path):
    _, asked = call(gate, "git push\n\x1b[2Jecho \u202eok\u061c\u200b\u2028.", answer=True)
    assert asked["message"] == "git push\n?[2Jecho ?ok???."


def test_the_dialog_stays_short_and_says_what_it_leaves_out(gate: Path):
    command = "echo start" + "\n" * 60 + "git push --force" + "\n" * 60 + "echo end"
    _, asked = call(gate, command)
    lines = asked["message"].split("\n")
    assert len(lines) == 6 and lines[0] == "echo start" and lines[-1] == "echo end"
    assert "[116 lines not shown" in lines[4]
    _, asked = call(gate, "echo " + "x" * 5000 + "; git push")
    assert len(asked["message"]) < 700 and "[4565 characters not shown]" in asked["message"]


@pytest.mark.parametrize("size", [90, 700, 5000])
def test_the_dialog_shows_a_push_at_the_end_of_a_long_line(gate: Path, size: int):
    push = "&& git push --force origin main"
    _, asked = call(gate, f"git commit -m '{'x' * size}' {push}")
    assert asked["message"].endswith(push)


def test_long_words_that_wrap_early_are_cut_too(gate: Path):
    _, asked = call(gate, "\n".join(["git push " + "x" * 71 + " " + "y" * 18] * 6))
    assert asked["message"].count("characters not shown") == 6


def test_wide_characters_get_half_the_room(gate: Path):
    _, asked = call(gate, "\n".join(["echo " + "\u754c" * 150] * 5 + ["git push " + "\u754c" * 150]))
    lines = asked["message"].split("\n")
    assert len(lines) == 6 and all(len(line) < 80 for line in lines)


def test_a_dash_in_a_long_message_does_not_cut_the_push(gate: Path):
    push = "&& git push --force origin main"
    _, asked = call(gate, f"git commit -m 'one \u2014 two\n\na\nb\nc {'x' * 90}' {push}")
    assert asked["message"].endswith(push)


def test_the_dialog_shows_a_push_on_the_last_line(gate: Path):
    _, asked = call(gate, "a\nb\nc\nd\ne\nf\n\tgit push\n")
    assert asked["message"].split("\n")[-1] == " git push"
