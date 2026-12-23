"""install.sh --target agents writes skill stubs into ~/.agents/skills and nothing else.

Runs the real scripts from a copy of the repo against a throwaway HOME.
"""
import os
import shlex
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
MARK = "Playbook command file: "
HINT = "refresh with: install.sh --target agents"


def run(script: str, repo: Path, home: Path, *args: str) -> subprocess.CompletedProcess[str]:
    home.mkdir(exist_ok=True)
    return subprocess.run(
        ["bash", str(repo / "scripts" / script), *args],
        env={**os.environ, "HOME": str(home)},
        capture_output=True,
        text=True,
    )


def core() -> list[str]:
    lib = REPO / "scripts" / "lib" / "agent-stubs.sh"
    return subprocess.run(
        ["bash", "-c", '. "$1"; echo $CORE', "_", str(lib)], capture_output=True, text=True, check=True
    ).stdout.split()


def ok(script: str, repo: Path, home: Path, *args: str) -> str:
    result = run(script, repo, home, *args)
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def install(repo: Path, home: Path) -> str:
    return ok("install.sh", repo, home, "--target", "agents")


def make_repo(dest: Path) -> Path:
    """The real scripts with three commands: enough for every ownership case."""
    for part in ("scripts/lib", "commands/core", "hooks"):
        (dest / part).mkdir(parents=True)
    for name in ("install.sh", "uninstall.sh", "lib/link-owner.sh", "lib/agent-stubs.sh"):
        shutil.copy(REPO / "scripts" / name, dest / "scripts" / name)
    for name in ("pb-a", "pb-b", "pb-c"):
        _ = (dest / "commands" / "core" / f"{name}.md").write_text(f'---\ntitle: "T: {name}"\n---\n# {name}\n')
    return dest


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return make_repo(tmp_path / "repo")


@pytest.fixture
def home(tmp_path: Path) -> Path:
    return tmp_path / "home"


def skills(home: Path) -> Path:
    return home / ".agents" / "skills"


def names(home: Path) -> list[str]:
    return sorted(p.name for p in skills(home).iterdir())


def source(home: Path, name: str) -> str:
    text = (skills(home) / name / "SKILL.md").read_text()
    return next(line for line in text.splitlines() if line.startswith(MARK))[len(MARK):]


def tree(root: Path) -> dict[str, str]:
    out = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            out[str(path.relative_to(root))] = f"-> {os.readlink(path)}"
        else:
            out[str(path.relative_to(root))] = path.read_text() if path.is_file() else "dir"
    return out


def test_every_command_gets_a_stub_both_readers_accept(home: Path):
    out = install(REPO, home)

    commands = {p.stem: p for p in (REPO / "commands").rglob("*.md")}
    assert names(home) == sorted(commands)
    assert len(core()) == len(set(core())) == 21 and set(core()) <= set(commands), "CORE names a command that is gone"
    assert f"Pi lists 21 of the {len(commands)} for the model" in out
    for name, command in commands.items():
        stub = skills(home) / name / "SKILL.md"
        assert not stub.is_symlink() and not stub.parent.is_symlink(), "Codex ignores a linked SKILL.md"
        assert len(stub.read_bytes()) < 8000, f"{name}: Codex cuts a named skill at 8,000 bytes"
        meta = yaml.safe_load(stub.read_text().split("---\n")[1])
        front = yaml.safe_load(command.read_text().split("---\n")[1])
        text = front.get("summary") or front["title"]
        hidden = {} if name in core() else {"disable-model-invocation": True}
        assert meta == {"name": name, "description": text, **hidden}
        assert text.strip(), f"{name}: a skill without a description is not loaded"
        assert Path(source(home, name)) == command
        assert "Read that file in full, then follow it. Words after the command name are its arguments." in stub.read_text()
        assert "do not open a file for them" in stub.read_text(), "a stub must not send the model to another tool's private file"


def test_agents_target_writes_only_the_shared_folder(repo: Path, home: Path):
    _ = install(repo, home)
    assert [p.name for p in home.iterdir()] == [".agents"]


def test_rerun_changes_nothing(repo: Path, home: Path):
    _ = install(repo, home)
    before = tree(home)
    _ = install(repo, home)
    assert tree(home) == before


def test_retired_command_is_pruned_and_a_new_title_arrives(repo: Path, home: Path):
    _ = install(repo, home)
    (repo / "commands" / "core" / "pb-a.md").unlink()
    _ = (repo / "commands" / "core" / "pb-b.md").write_text('---\ntitle: "New"\n---\n')

    out = install(repo, home)

    assert names(home) == ["pb-b", "pb-c"], out
    assert 'description: "New"' in (skills(home) / "pb-b" / "SKILL.md").read_text()


def test_a_summary_is_the_description_and_the_body_is_never_read_for_one(repo: Path, home: Path):
    core = repo / "commands" / "core"
    _ = (core / "pb-a.md").write_text('---\ntitle: "T"\nsummary: "Says the job"\n---\n')
    _ = (core / "pb-b.md").write_text('---\ntitle: "T"\n---\n```yaml\nsummary: "a sample"\n```\n')
    _ = (core / "pb-c.md").write_text('no front matter\n---\ntitle: x\n')

    _ = install(repo, home)

    found = {n: (skills(home) / n / "SKILL.md").read_text().splitlines()[2] for n in names(home)}
    assert found == {"pb-a": 'description: "Says the job"', "pb-b": 'description: "T"', "pb-c": "description: pb-c"}


def test_what_the_user_put_there_survives_install_and_uninstall(repo: Path, home: Path, tmp_path: Path):
    own = skills(home) / "pb-a"
    own.mkdir(parents=True)
    _ = (own / "SKILL.md").write_text("---\nname: pb-a\ndescription: mine\n---\n")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (skills(home) / "pb-b").symlink_to(elsewhere)
    (skills(home) / "pb-c").symlink_to(tmp_path / "gone")
    before = tree(home)

    out = install(repo, home)
    assert out.count("Skipped: /") == 3, out
    assert tree(home) == before and list(elsewhere.iterdir()) == []

    _ = ok("uninstall.sh", repo, home)
    assert tree(home) == before


def test_a_marker_naming_another_command_is_not_ours(repo: Path, home: Path):
    own = skills(home) / "pb-a"
    own.mkdir(parents=True)
    text = f"---\nname: pb-a\ndescription: mine\n---\n{MARK}{repo}/commands/core/pb-b.md\n"
    _ = (own / "SKILL.md").write_text(text)

    _ = install(repo, home)
    _ = ok("uninstall.sh", repo, home)

    assert (own / "SKILL.md").read_text() == text


def test_a_linked_skill_file_is_not_written_through(repo: Path, home: Path, tmp_path: Path):
    _ = install(repo, home)
    stub = skills(home) / "pb-a" / "SKILL.md"
    victim = tmp_path / "victim.md"
    _ = shutil.copy(stub, victim)
    before = victim.read_text()
    stub.unlink()
    stub.symlink_to(victim)
    _ = (repo / "commands" / "core" / "pb-a.md").write_text('---\ntitle: "New"\n---\n')

    _ = install(repo, home)
    _ = ok("uninstall.sh", repo, home)

    assert stub.is_symlink() and victim.read_text() == before


def test_uninstall_without_a_flag_clears_both_places(repo: Path, home: Path):
    _ = ok("install.sh", repo, home)
    _ = install(repo, home)

    _ = ok("uninstall.sh", repo, home)

    assert names(home) == []
    assert list((home / ".claude" / "commands").iterdir()) == []


def test_uninstall_keeps_a_folder_the_user_added_to(repo: Path, home: Path):
    _ = install(repo, home)
    note = skills(home) / "pb-a" / "notes.txt"
    _ = note.write_text("mine\n")

    out = ok("uninstall.sh", repo, home)

    assert names(home) == ["pb-a"] and [p.name for p in note.parent.iterdir()] == ["notes.txt"], out


def test_second_clone_takes_over_and_the_first_leaves_it_alone(repo: Path, home: Path, tmp_path: Path):
    other = make_repo(tmp_path / "other")
    _ = install(repo, home)
    _ = install(other, home)
    assert source(home, "pb-a").startswith(str(other))

    _ = ok("uninstall.sh", repo, home)

    assert names(home) == ["pb-a", "pb-b", "pb-c"]


@pytest.mark.parametrize("then", ["install", "uninstall"])
def test_a_live_clones_stub_is_left_while_its_file_is_away(repo: Path, home: Path, tmp_path: Path, then: str):
    other = make_repo(tmp_path / "other")
    extra = other / "commands" / "core" / "pb-new.md"
    _ = extra.write_text("---\ntitle: N\n---\n")
    _ = install(other, home)
    extra.unlink()

    _ = install(repo, home) if then == "install" else ok("uninstall.sh", repo, home)

    assert "pb-new" in names(home)
    _ = install(other, home)
    assert "pb-new" not in names(home), "its own clone prunes it"


def test_a_folder_without_a_skill_file_is_filled(repo: Path, home: Path):
    (skills(home) / "pb-a").mkdir(parents=True)
    _ = (skills(home) / "pb-a" / ".SKILL.abc123").write_text("cut off")
    (skills(home) / "pb-b").mkdir()
    note = skills(home) / "pb-b" / "notes.txt"
    _ = note.write_text("mine\n")

    _ = install(repo, home)
    assert all((skills(home) / n / "SKILL.md").is_file() for n in ("pb-a", "pb-b", "pb-c"))
    _ = ok("uninstall.sh", repo, home)

    assert names(home) == ["pb-b"] and note.read_text() == "mine\n"


def test_a_clone_without_commands_fails_and_removes_nothing(repo: Path, home: Path):
    _ = install(repo, home)
    for file in (repo / "commands").rglob("*.md"):
        file.unlink()

    result = run("install.sh", repo, home, "--target", "agents")

    assert result.returncode == 1 and names(home) == ["pb-a", "pb-b", "pb-c"]


def test_a_command_without_a_title_is_named_after_its_file(repo: Path, home: Path):
    _ = (repo / "commands" / "core" / "pb-a.md").write_text("draft\n")
    _ = install(repo, home)
    assert names(home) == ["pb-a", "pb-b", "pb-c"]
    assert "description: pb-a\n" in (skills(home) / "pb-a" / "SKILL.md").read_text()


def test_uninstall_speaks_only_of_what_is_there(repo: Path, home: Path):
    _ = install(repo, home)
    out = ok("uninstall.sh", repo, home)
    assert "Not found" not in out and "Left in place" not in out

    (home / ".pi/agent/extensions/external-action-gate").mkdir(parents=True)
    out = ok("uninstall.sh", repo, home)
    assert out.count("Left in place") == 1 and "Pi's gate" in out


@pytest.mark.parametrize("then", ["install", "uninstall"])
def test_moved_repo(repo: Path, home: Path, tmp_path: Path, then: str):
    _ = install(repo, home)
    moved = repo.rename(tmp_path / "moved")

    if then == "install":
        _ = install(moved, home)
        assert {source(home, n) for n in names(home)} == {str(p) for p in (moved / "commands").rglob("*.md")}
    else:
        _ = ok("uninstall.sh", moved, home)
        assert names(home) == []


def test_symlinked_skills_folder_and_repo_path(repo: Path, home: Path, tmp_path: Path):
    real = tmp_path / "real"
    real.mkdir()
    (home / ".agents").mkdir(parents=True)
    skills(home).symlink_to(real)
    alias = tmp_path / "alias"
    alias.symlink_to(repo)

    _ = install(alias, home)
    assert len(list(real.iterdir())) == 3
    _ = ok("uninstall.sh", repo, home)

    assert list(real.iterdir()) == [] and skills(home).is_symlink()


def test_default_run_never_creates_the_shared_folder(repo: Path, home: Path):
    out = ok("install.sh", repo, home)
    assert [p.name for p in home.iterdir()] == [".claude"] and HINT not in out


def test_default_run_points_at_this_repos_stubs_only(repo: Path, home: Path, tmp_path: Path):
    _ = install(make_repo(tmp_path / "other"), home)
    assert HINT not in ok("install.sh", repo, home), "another clone's stubs"
    _ = install(repo, home)
    before = tree(home / ".agents")
    assert HINT in ok("install.sh", repo, home)
    assert tree(home / ".agents") == before


@pytest.mark.parametrize("dest, made", [
    ("commands/pb-a.md", "commands/core/pb-a.md"),
    ("skills/pb-s", "skills/pb-s"),
    ("context-bar.sh", "scripts/context-bar.sh"),
])
def test_default_run_replaces_its_own_or_a_dangling_link_only(repo: Path, home: Path, tmp_path: Path, dest: str, made: str):
    (repo / "skills" / "pb-s").mkdir(parents=True)
    _ = (repo / "skills" / "pb-s" / "SKILL.md").write_text("x\n")
    _ = (repo / "scripts" / "context-bar.sh").write_text("x\n")
    other = shutil.copytree(repo, tmp_path / "other")
    link = home / ".claude" / dest
    link.parent.mkdir(parents=True)
    link.symlink_to(other / made)

    out = ok("install.sh", repo, home)
    assert link.readlink() == other / made
    assert f"links to {other / made}, outside this repo" in out

    _ = other.rename(tmp_path / "moved")
    _ = ok("install.sh", repo, home)
    assert link.readlink() == repo / made, "a dangling link is replaced"
    assert "Skipped" not in ok("install.sh", repo, home), "our own link is replaced"


def test_the_compare_command_for_a_differing_gate_hook_runs_from_any_path(home: Path, tmp_path: Path):
    repo = make_repo(tmp_path / "o's repo")
    hook, live = repo / "hooks/external-action-gate.sh", home / ".claude/hooks/external-action-gate.sh"
    live.parent.mkdir(parents=True)
    _ = hook.write_text("new\n"), live.write_text("mine\n")
    command = ok("install.sh", repo, home).split("Compare (< is yours): ")[1].split("\n")[0]
    result = subprocess.run(["bash", "-c", command], cwd="/", capture_output=True, text=True)
    assert "< mine" in result.stdout and "> new" in result.stdout, result.stdout + result.stderr
    assert live.read_text() == "mine\n"


def test_a_second_clone_is_told_once_how_to_switch(repo: Path, home: Path, tmp_path: Path):
    switch = "Another playbook clone is installed"
    other = make_repo(tmp_path / "other's clone")
    assert switch not in ok("install.sh", other, home)
    out = ok("install.sh", repo, home)
    assert out.count(switch) == 1
    assert ["bash", f"{other}/scripts/uninstall.sh"] in [shlex.split(x) for x in out.splitlines() if x.startswith("  bash ")]

    _ = ok("uninstall.sh", other, home)
    assert "Skipped" not in ok("install.sh", repo, home)
    assert (home / ".claude/commands/pb-a.md").readlink() == repo / "commands/core/pb-a.md"


def test_a_link_into_a_plain_folder_names_no_uninstaller(repo: Path, home: Path, tmp_path: Path):
    mine = tmp_path / "pb-a.md"
    _ = mine.write_text("mine\n")
    link = home / ".claude/commands/pb-a.md"
    link.parent.mkdir(parents=True)
    link.symlink_to(mine)
    out = ok("install.sh", repo, home)
    assert "Skipped" in out and "uninstall" not in out


def test_target_claude_is_the_default(repo: Path, tmp_path: Path):
    one, two = tmp_path / "one", tmp_path / "two"
    _ = ok("install.sh", repo, one)
    _ = ok("install.sh", repo, two, "--target=claude")
    assert tree(one) == tree(two)


@pytest.mark.parametrize("args", [["--target"], ["--target", "codex"], ["--targt", "agents"], ["agents"]])
def test_bad_arguments_install_nothing(repo: Path, home: Path, args: list[str]):
    result = run("install.sh", repo, home, *args)
    assert result.returncode == 2 and "Usage:" in result.stderr
    assert list(home.iterdir()) == []
