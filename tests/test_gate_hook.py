"""hooks/external-action-gate.sh asks on known external-action shapes.

Each case pipes the PreToolUse JSON Claude Code sends and asserts the matched
label, so a hook that asks for another reason (jq missing) cannot pass a case.
KNOWN_MISSES is the hook's gap list: each asserts "ask" under xfail(strict=True),
so closing a gap fails until its entry is deleted. KNOWN_FALSE_POSITIVES is the
reverse, asserting silence.
"""
import json
import shutil
import subprocess
from pathlib import Path
from typing import cast

import pytest

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "external-action-gate.sh"


def run_hook(
    command: str, env: dict[str, str] | None = None, payload: str | None = None, timeout: float | None = None
) -> subprocess.CompletedProcess[str]:
    if payload is None:
        payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
    return subprocess.run(
        ["/bin/bash", str(HOOK)], input=payload, capture_output=True, text=True, env=env, timeout=timeout
    )


PREFIX, SUFFIX = "external-action-gate: ", " -- needs your explicit go"


def labels(got: str) -> list[str]:
    assert got.startswith(PREFIX) and got.endswith(SUFFIX), got
    return got[len(PREFIX) : -len(SUFFIX)].split("; ")


def reason(result: subprocess.CompletedProcess[str]) -> str | None:
    """The ask reason, or None when the hook stayed silent."""
    assert result.returncode == 0, result.stderr
    if not result.stdout.strip():
        return None
    out = cast(dict[str, dict[str, str]], json.loads(result.stdout))["hookSpecificOutput"]
    assert out["permissionDecision"] == "ask"
    return out["permissionDecisionReason"]


ASKS = [
    ("git push origin main", "git push"),
    ("git -C /x push", "git push"),
    ("git -c core.x=y push", "git push"),
    ("git push --follow-tags origin main", "git push"),
    ("cd repo && git push", "git push"),
    ("echo 'then git push'", "git push"),
    ("git send-pack remote", "git send-pack"),
    ("git reset --hard HEAD~1", "git reset --hard"),
    ("git checkout -- .", "git checkout/restore ."),
    ("git checkout .", "git checkout/restore ."),
    ("git restore .", "git checkout/restore ."),
    ("git restore -- .", "git checkout/restore ."),
    ("git clean -fd", "git clean -f"),
    ("git clean --force", "git clean -f"),
    ("/usr/bin/git push", "git push"),
    ("GIT push", "git push"),
    ("git -P push", "git push"),
    ("git --git-dir .git push", "git push"),
    ("gh -R x/y pr merge 3", "gh pr/issue write"),
    ("gh -Rx/y pr merge 3", "gh pr/issue write"),
    ("gh --repo x/y release create v1", "gh release write"),
    ("gh issue delete 5", "gh pr/issue write"),
    ("gh issue transfer 5 x/z", "gh pr/issue write"),
    ("gh pr create --fill", "gh pr/issue write"),
    ("gh pr merge 3", "gh pr/issue write"),
    ("gh issue comment 4 -b x", "gh pr/issue write"),
    ("gh release create v1", "gh release write"),
    ("gh repo delete x/y", "gh repo write"),
    ("gh workflow run deploy.yml", "gh workflow run"),
    ("gh run rerun 12", "gh workflow run"),
    ("gh api -X DELETE repos/x/y", "gh api write method"),
    ("gh api repos/x/y/issues -f title=t", "gh api with fields (defaults to POST)"),
    ("npm publish", "publish"),
    ("pnpm publish", "publish"),
    ("yarn publish", "publish"),
    ("docker push img", "publish"),
    ("twine upload dist/*", "publish"),
    ("npx wrangler deploy", "worker deploy"),
    ("gh release delete v1 --yes", "gh release delete"),
    ("gh release delete-asset v1 a.zip", "gh release delete"),
    ("gh release -R o/r delete v1", "gh release delete"),
    ("gh -R o/r release delete v1", "gh release delete"),
    ("gh release edit v1 --draft", "gh release write"),
    ("gh release upload v1 a.zip", "gh release write"),
    ("gh release new v1", "gh release write"),
    ("gh pr new --fill", "gh pr/issue write"),
    ("gh issue new", "gh pr/issue write"),
    ("gh repo new x", "gh repo write"),
    ("gh pr lock 3", "gh pr/issue write"),
    ("gh issue lock 3", "gh pr/issue write"),
    ("gh pr --repo o/r update-branch 3", "gh pr/issue write"),
    ("gh repo unarchive o/r", "gh repo write"),
    ("gh label create bug", "gh label create"),
    ("gh label -R o/r delete bug --yes", "gh label/cache/project delete"),
    ("gh --repo=o/r label create bug", "gh label create"),
    ("gh cache delete --all", "gh label/cache/project delete"),
    ("gh cache -R o/r delete 12", "gh label/cache/project delete"),
    ("gh project delete 1 --owner o", "gh label/cache/project delete"),
    ("gh project edit 1 --visibility PUBLIC", "gh project edit"),
    ("gh auth logout", "gh auth credential"),
    ("gh extension remove x", "gh key/extension/codespace write"),
    ("gh ext uninstall x", "gh key/extension/codespace write"),
    ("wrangler auth token", "wrangler auth token"),
    ('echo "$(wrangler auth token)"', "wrangler auth token"),
    ("wrangler auth token|pbcopy", "wrangler auth token"),
    ("wrangler d1 create db", "wrangler write"),
    ("npx wrangler@4 d1 time-travel restore db --bookmark=x", "wrangler write"),
    ("wrangler kv namespace create KV", "wrangler write"),
    ("wrangler kv:namespace create KV", "wrangler write"),
    ("wrangler --config w.toml versions upload", "wrangler write"),
    ("wrangler versions upload;echo ok", "wrangler write"),
    ("(cd w && wrangler rollback)", "wrangler write"),
    ("wrangler deploy&&echo ok", "worker deploy"),
    ("echo `wrangler deploy`", "worker deploy"),
    ('bash -c "cd w && wrangler deploy"', "worker deploy"),
    ("bash -c 'cd w && wrangler deploy'", "worker deploy"),
    (r'ssh h "bash -c \"cd w && wrangler deploy\""', "worker deploy"),
    ("wrangler deploy>out.txt", "worker deploy"),
    ("wrangler secret bulk<s.json", "wrangler write"),
    ("gh secret set X", "gh secret write"),
    ("gh secret delete X", "gh secret write"),
    ("gh variable set X", "gh secret write"),
    ("gh auth token", "gh auth credential"),
    ("gh auth refresh -s repo", "gh auth credential"),
    ("gh auth status --show-token", "gh auth credential"),
    ("gh pr ready 3", "gh pr/issue write"),
    ("gh repo sync", "gh repo write"),
    ("gh repo fork o/r", "gh repo write"),
    ("gh workflow enable ci.yml", "gh workflow/run control"),
    ("gh run cancel 12", "gh workflow/run control"),
    ("gh gist create f", "gh gist write"),
    ("npx wrangler secret put KEY", "wrangler write"),
    ("wrangler secret delete KEY", "wrangler write"),
    ("wrangler secret bulk s.json", "wrangler write"),
    ("wrangler delete", "wrangler write"),
    ("wrangler rollback", "wrangler write"),
    ("wrangler login", "wrangler write"),
    ("wrangler d1 execute db --file=x.sql --remote", "wrangler write"),
    ("wrangler d1 migrations apply db --remote", "wrangler write"),
    ("wrangler kv key put k v --binding=B", "wrangler write"),
    ("wrangler kv bulk delete f.json --binding=B", "wrangler write"),
    ("wrangler r2 object delete b/k", "wrangler write"),
    ("wrangler pages project delete p", "wrangler write"),
    ("wrangler --config w.toml secret put KEY", "wrangler write"),
    ("gh secret -R o/r set X", "gh secret write"),
    ("gh pr --repo=o/r merge 3", "gh pr/issue write"),
    ("gh run -R o/r cancel 12", "gh workflow/run control"),
    ("gh auth status --show-token=true", "gh auth credential"),
    ("gh auth status -th github.com", "gh auth credential"),
    ("gh auth status -t|grep token", "gh auth credential"),
    ("gh auth status --show-token;echo ok", "gh auth credential"),
    ('echo "$(gh auth status -t)"', "gh auth credential"),
    ('bash -c "cd w && gh auth status -t"', "gh auth credential"),
    ("gh extension install o/r", "gh key/extension/codespace write"),
    ("gh ssh-key add k.pub", "gh key/extension/codespace write"),
    ("gh repo deploy-key add k.pub", "gh key/extension/codespace write"),
    ("gh repo deploy-key -R o/r add k.pub", "gh key/extension/codespace write"),
    ("gh codespace delete -c x", "gh key/extension/codespace write"),
    ("wrangler kv:key put k v --binding=B", "wrangler write"),
    ("wrangler secret:bulk s.json", "wrangler write"),
    ("wrangler d1 execute db --remote=true --command x", "wrangler write"),
    ("wrangler r2 object put b/k --file=x", "wrangler write"),
    ("wrangler kv bulk put f.json --binding=B", "wrangler write"),
    ("gh gpg-key add k.asc", "gh key/extension/codespace write"),
    ("gh auth login", "gh auth credential"),
    ("npm run worker:deploy", "worker deploy"),
    ("rm -rf build", "rm -r"),
    ("rm -r -f build", "rm -r"),
    ("rm -f -r build", "rm -r"),
    ("rm -Rf build", "rm -r"),
    ("rm -fR build", "rm -r"),
    ("rm --recursive --force build", "rm -r"),
    ("rm -r build", "rm -r"),
    ("rm --rec build", "rm -r"),
    ('rm -rf"" build', "rm -r"),
    (r"rm -r\f build", "rm -r"),
    # a quoted ; & or | stays inside its segment
    ("gh api repos/o/r/issues --jq '.number | tostring' -f title=t", "gh api with fields (defaults to POST)"),
    ("gh api graphql --jq '.data | .x' -f query=q", "gh api with fields (defaults to POST)"),
    ("gh api 'repos/o/r/issues?a=1&b=2' -X POST", "gh api write method"),
    ("gh api repos/o/r --jq '.[] | .x' --method POST", "gh api write method"),
    ("wrangler --config 'a|b' deploy", "worker deploy"),
    ("git clean -d -n -- 'x;y' -f", "git clean -f"),
    # normalised: one case, backslash-newline joined with a space
    ("GH pr merge 3", "gh pr/issue write"),
    ("RM -rf build", "rm -r"),
    ("NPM publish", "publish"),
    ("rm \\\n  -rf build", "rm -r"),
    ("gh api -X post repos/x/y", "gh api write method"),
    ("echo C:\\\\\nrm -rf build", "rm -r"),
    # SEG cannot read these, so the rule's later words ask anywhere in the line (fail closed)
    (r'git reset \" --hard', "git reset --hard (segment not inspectable)"),
    ('git reset "x --hard', "git reset --hard (segment not inspectable)"),
    (r"git clean -e $'it\'s' -f", "git clean -f (segment not inspectable)"),
    (r"git clean -e 'a'\''b' -f", "git clean -f (segment not inspectable)"),
    (r"git reset a\;b --hard", "git reset --hard (segment not inspectable)"),
    ("gh api $(echo repos/o/r | cat) -X POST", "gh api write method (segment not inspectable)"),
    ("gh api `echo repos/o/r | cat` -X POST", "gh api write method (segment not inspectable)"),
    ("git reset HEAD~1 2>&1 --hard", "git reset --hard (segment not inspectable)"),
    ("git reset HEAD~1 &>/dev/null --hard", "git reset --hard (segment not inspectable)"),
    ("git reset 'x --hard", "git reset --hard (segment not inspectable)"),
]


@pytest.mark.parametrize("command,label", ASKS)
def test_asks_with_the_matched_label(command: str, label: str):
    got = reason(run_hook(command))
    assert got is not None, f"{command!r} should ask"
    assert label in labels(got)


def test_chained_command_reports_every_label():
    got = reason(run_hook("git push origin a && gh release create v1"))
    assert got is not None
    assert labels(got) == ["git push", "gh release write"]


def test_release_delete_is_named_beside_a_create():
    got = reason(run_hook("gh release create v2 && gh release delete v1 --yes"))
    assert got is not None
    assert labels(got) == ["gh release write", "gh release delete"]
    got = reason(run_hook("gh release delete v1 --yes"))
    assert got is not None
    assert labels(got) == ["gh release delete"]


LONG = {
    "plain": "echo " + "lorem ipsum " * 1400,
    "quotes": "echo " + "'a' \"b\" " * 2000,
    "continuations": "echo" + " \\\n  ab" * 2300,
}


@pytest.mark.parametrize("filler", LONG.values(), ids=LONG.keys())
@pytest.mark.parametrize("tail,expected", [("", None), ("; git push", ["git push"]), ("; git \\\n push", ["git push"])])
def test_a_long_command_is_read_to_its_end(filler: str, tail: str, expected: list[str] | None):
    """A hook that reaches its timeout lets the command through; 16 KB takes well under a second."""
    got = reason(run_hook(filler + tail, timeout=20))
    assert (labels(got) if got else None) == expected


SILENT = [
    "git status",
    "git log --oneline -5",
    "gh pr view 3",
    "gh release list",
    "rm -f one-file",
    "rm one-file && ls -R",
    "rm -f old-report",
    "grep -n push notes.md",
    "git --no-pager log --oneline",
    "git restore --staged .",
    "rm -f out.txt\ngrep -rn foo .",
    "git clean -n && ls -lF",
    "git --no-pager grep -n push",
    "rm -f $(find . -name '*.pyc' -print)",
    "git clean -n && ls -lf",
    "git reset --soft HEAD~1 && grep --hard x",
    # an unreadable segment asks only when the rule's later words follow
    "git reset HEAD~1 2>&1",
    "gh api $(echo repos/o/r) --jq .x",
    "git clean -n 'unbalanced",
    "gh auth status",
    "gh api repos/o/r",
    "gh secret list",
    "gh run list --limit 1",
    "npx wrangler whoami",
    "wrangler d1 execute db --file=x.sql",
    "wrangler secret list",
    "grep -n wrangler package.json",
    "grep -c gh notes.md",
    "gh auth status --active",
    "gh auth status -h github.com",
    "gh extension list",
    "gh repo deploy-key list",
    "wrangler kv key get k --binding=B",
    "gh release view v1",
    "gh release download v1",
    "gh pr list --label lock",
    "gh issue view 3",
    "gh repo view o/r",
    "gh repo list --archived",
    "gh label list",
    "gh label -R o/r list --search delete",
    "gh cache list",
    "gh cache list --key delete",
    "gh project list",
    "gh project view 1 --owner o",
    "gh extension search x",
    "wrangler d1 list",
    "wrangler d1 info db",
    "wrangler d1 time-travel info db",
    "wrangler d1 migrations create db init",
    "wrangler kv namespace list",
    "wrangler kv:namespace list",
    "wrangler versions list",
    "wrangler versions view x",
    "wrangler dev --config deploy.toml",
    "wrangler dev; cat delete.sql",
    "wrangler d1 execute db --remote=false --command x",
]


@pytest.mark.parametrize("command", SILENT)
def test_read_only_commands_stay_silent(command: str):
    assert reason(run_hook(command)) is None


KNOWN_MISSES = [
    r"\git push",
    '"git" push',
    'g""it push',
    'eval "git push"',
    'sh -c "git push"',
    "bash -c 'git push'",
    "git -c alias.p=push p origin main",
    "curl -X POST https://api.github.com/repos/x/y/issues",
    "python3 -c 'import subprocess; subprocess.run([\"git\", \"push\"])'",
    "./scripts/release.sh",
    "make release",
    "npm run deploy",
    "gh alias set x 'secret set'",
    "npx wrangler@3.20.0 d1 execute db --command=x",
    "gh api repos/x/y/issues -ftitle=t",
    'rm "-rf" build',
    "git restore --worktree .",
    "git checkout HEAD -- .",
    "rm $(echo x) -rf build",
    "git --attr-source HEAD push",
    "gh pr --title=x create",
    'gh -R "$(git remote get-url origin)" pr merge 3',
    "gh project item-delete 1 --id x",
    "gh label edit bug --name b",
    "wrangler r2 bucket create b",
    "wrangler secret --env prod put K",
]


@pytest.mark.xfail(strict=True, reason="known gap: delete the entry when the hook catches it")
@pytest.mark.parametrize("command", KNOWN_MISSES)
def test_known_miss(command: str):
    assert reason(run_hook(command)) is not None


KNOWN_FALSE_POSITIVES = [
    "git rm -r --cached build",
]


@pytest.mark.xfail(strict=True, reason="known false positive: delete the entry when the hook stays silent")
@pytest.mark.parametrize("command", KNOWN_FALSE_POSITIVES)
def test_known_false_positive(command: str):
    assert reason(run_hook(command)) is None


EVERY_COMMAND = [c for c, _ in ASKS] + SILENT + KNOWN_MISSES + KNOWN_FALSE_POSITIVES


@pytest.mark.parametrize("command", EVERY_COMMAND)
def test_decision_survives_case_and_line_continuation(command: str):
    """Same decision upper-cased or split by backslash-newline (pinned ASKS cover what this cannot)."""
    asks = reason(run_hook(command)) is not None
    for variant in (command.upper(), command.replace(" ", " \\\n  ", 1)):
        assert (reason(run_hook(variant)) is not None) == asks, repr(variant)


def test_jq_missing_asks_on_everything(tmp_path: Path):
    got = reason(run_hook("git status", env={"PATH": str(tmp_path)}))
    assert got is not None and "jq missing" in got


def test_normalise_failure_asks(tmp_path: Path):
    jq = shutil.which("jq")
    assert jq, "jq is needed to reach the normalise step"
    (tmp_path / "jq").symlink_to(jq)
    got = reason(run_hook("git status", env={"PATH": str(tmp_path)}))
    assert got is not None and "normalise failed" in got


@pytest.mark.parametrize("payload", ["not json", "", '{"tool_input": {"cmd": "git push"}}'])
def test_unreadable_input_asks(payload: str):
    got = reason(run_hook("", payload=payload))
    assert got is not None and "input not parsed" in got


def run_install(home: Path, **env: str) -> subprocess.CompletedProcess[str]:
    script = HOOK.parent.parent / "scripts" / "install.sh"
    return subprocess.run(
        ["bash", str(script)], env={"PATH": "/usr/bin:/bin", "HOME": str(home), **env},
        capture_output=True, text=True,
    )


def oldest_committed_hook() -> bytes:
    repo = HOOK.parent.parent
    blobs = subprocess.run(
        ["git", "-C", str(repo), "log", "--format=", "--raw", "--no-abbrev", "--", "hooks/external-action-gate.sh"],
        capture_output=True, text=True, check=True,
    ).stdout.split()
    blob = [b for b in blobs if len(b) == 40 and b.strip("0")][-1]
    return subprocess.run(["git", "-C", str(repo), "cat-file", "blob", blob], capture_output=True, check=True).stdout


def hook_dest(home: Path) -> Path:
    dest = home / ".claude" / "hooks" / "external-action-gate.sh"
    dest.parent.mkdir(parents=True, exist_ok=True)
    return dest


def test_install_copies_the_hook_and_keeps_a_changed_copy(tmp_path: Path):
    dest = tmp_path / ".claude" / "hooks" / "external-action-gate.sh"

    assert run_install(tmp_path).returncode == 0
    assert dest.is_file() and not dest.is_symlink(), "a link would follow the checkout"
    assert dest.read_bytes() == HOOK.read_bytes()

    _ = dest.write_text("# local edit\n")
    result = run_install(tmp_path)
    assert result.returncode == 0
    assert dest.read_text() == "# local edit\n", "a changed copy is the user's, not install's"
    assert "differs from hooks/" in result.stdout


def test_install_replaces_a_committed_older_copy(tmp_path: Path):
    old = oldest_committed_hook()
    assert old != HOOK.read_bytes()
    dest = hook_dest(tmp_path)
    _ = dest.write_bytes(old)
    result = run_install(tmp_path)
    assert result.returncode == 0, result.stderr
    assert dest.read_bytes() == HOOK.read_bytes(), "an unedited older install is replaced"


def test_install_keeps_the_old_copy_when_the_new_one_cannot_be_written(tmp_path: Path):
    fake = tmp_path / "bin"
    fake.mkdir()
    _ = (fake / "cp").write_text('#!/bin/sh\necho partial > "$2"\nexit 1\n')
    (fake / "cp").chmod(0o755)
    old = oldest_committed_hook()
    dest = hook_dest(tmp_path)
    _ = dest.write_bytes(old)
    assert run_install(tmp_path, PATH=f"{fake}:/usr/bin:/bin").returncode != 0
    assert dest.is_file() and dest.read_bytes() == old, "a failed update keeps the working hook"


@pytest.mark.parametrize("kind", ["file", "directory"])
def test_install_replaces_a_symlinked_copy(tmp_path: Path, kind: str):
    target = tmp_path / "elsewhere"
    _ = target.write_text("# linked\n") if kind == "file" else target.mkdir()
    dest = hook_dest(tmp_path)
    dest.symlink_to(target)
    assert run_install(tmp_path).returncode == 0
    assert dest.is_file() and not dest.is_symlink()
    assert dest.read_bytes() == HOOK.read_bytes()


@pytest.mark.parametrize("why", ["not a checkout", "git fails"])
def test_install_keeps_an_older_copy_when_git_cannot_say(tmp_path: Path, why: str):
    if why == "not a checkout":
        env = {"GIT_DIR": str(tmp_path / "none")}
    else:
        fake = tmp_path / "bin"
        fake.mkdir()
        _ = (fake / "git").write_text("#!/bin/sh\nexit 1\n")
        (fake / "git").chmod(0o755)
        env = {"PATH": f"{fake}:/usr/bin:/bin"}
    dest = hook_dest(tmp_path)
    _ = dest.write_bytes(oldest_committed_hook())
    result = run_install(tmp_path, **env)
    assert result.returncode == 0, result.stderr
    assert dest.read_bytes() == oldest_committed_hook(), "unverifiable, so kept"
    assert "differs from hooks/" in result.stdout
