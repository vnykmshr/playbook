"""scripts/desk: a private desk's guards, run on fixture desks.

Each test builds a desk under tmp_path from the scripts as shipped. Git runs with a scrubbed
environment and no global or system config, and fake gh and gitleaks come first on PATH, so no
test reaches GitHub, the real gitleaks, the caller's git config or this repository.
"""
import json
import secrets
import shutil
import string
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import final

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts" / "desk"
BASH = "/bin/bash" if Path("/bin/bash").exists() else shutil.which("bash") or "bash"
CANARY = "CANARY-DESK-SECRET"
GIT_ONLY = "CANARY-GIT-MODE-ONLY"
URL = "git@github.com:o/desk.git"
ZERO = "0" * 40

FAKE_GITLEAKS = """#!/bin/sh
# dir <path> | git <repo> --log-opts=<range> | stdin: rc 1 when the canary or a GitHub token shape is in what
# would be scanned. The git-mode canary stands for a rule that needs a file name: only git mode sees it.
# As the real one does, dir and git skip files by type and read content only: no names, no messages.
leak='CANARY-DESK-SECRET|ghp_[A-Za-z0-9]{36}'
export LC_ALL=C
case "$1" in
  stdin) grep -aqE "$leak" && { echo "leaks found: 1" >&2; exit 1; }; exit 0 ;;
  dir) grep -rqE --exclude='*.svg' --exclude='*.pdf' --exclude=package-lock.json "$leak" "$2" &&
         { echo "leaks found: 1" >&2; exit 1; }
       grep -rqE --include='*.tf' 'password = .[A-Za-z0-9]{8,20}' "$2" && { echo "leaks found: 1" >&2; exit 1; }
       exit 0 ;;
  git) range=""
       for a in "$@"; do case "$a" in --log-opts=*) range="${a#--log-opts=}" ;; esac; done
       git -C "$2" log -p --format= $range -- . ':!*.svg' ':!*.pdf' ':!*package-lock.json' | sed -n '/^+++ /d; s/^+//p' |
         grep -aqE "$leak|CANARY-GIT-MODE-ONLY" && { echo "leaks found: 1" >&2; exit 1; }
       exit 0 ;;
esac
echo "fake gitleaks: unexpected $*" >&2; exit 9
"""

FAKE_GH = """#!/bin/sh
# api <endpoint> ... --jq <expr>: answers from $FAKE_GH/<endpoint, / as _>.json; no file, rc 1.
[ "$1" = api ] || exit 9
f="$FAKE_GH/$(printf %s "$2" | tr / _).json"
[ -f "$f" ] || { echo "fake gh: no answer for $2" >&2; exit 1; }
shift 2
q=.
while [ $# -gt 0 ]; do case "$1" in --jq) q="$2"; shift 2 ;; *) shift ;; esac; done
jq -r "$q" "$f"
"""

GOOD_GH = {
    "repos_o_desk": {"visibility": "private", "fork": False, "allow_forking": False, "forks_count": 0,
                     "owner": {"type": "Organization"}},
    "repos_o_desk_keys": [],
    "user": {"login": "me"},
    "repos_o_desk_collaborators": [{"login": "me"}],
}


def _need(tool: str) -> str:
    path = shutil.which(tool)
    assert path, f"{tool} is required by scripts/desk and by these tests"
    return path


@final
class Kit:
    """A source dir, a desk wired to it, and the environment both run in."""

    def __init__(self, tmp: Path, desk: Path | None = None):
        self.tmp = tmp
        self.src = tmp / "src"
        self.desk = desk or tmp / "desk"
        (tmp / "home").mkdir()
        (tmp / "t").mkdir()
        tools = tmp / "tools"
        tools.mkdir()
        for tool in ("git", "jq", "rsync", "find", "mktemp"):
            (tools / tool).symlink_to(_need(tool))
        self.fakes = tmp / "fakes"
        self.fakes.mkdir()
        for name, body in (("gitleaks", FAKE_GITLEAKS), ("gh", FAKE_GH)):
            _ = (self.fakes / name).write_text(body)
            (self.fakes / name).chmod(0o755)
        self.gh = tmp / "gh"
        self.gh.mkdir()
        self.answer(**GOOD_GH)
        self.env = {
            "PATH": f"{self.fakes}:{tools}:/usr/bin:/bin",
            "HOME": str(tmp / "home"),
            "TMPDIR": str(tmp / "t"),
            "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "FAKE_GH": str(self.gh),
            "PB_DESK_SRC": str(SCRIPTS),
        }
        _ = self.put("CLAUDE.md", "instructions\n")
        _ = self.put("notes/a.md", "a\n")
        _ = self.put("notes/deep/b.md", "b\n")
        (self.desk / "bin").mkdir(parents=True)
        (self.desk / ".githooks").mkdir()
        for script in SCRIPTS.glob("*.sh"):
            _ = shutil.copy2(script, self.desk / "bin" / script.name)
        _ = shutil.copy2(SCRIPTS / "pre-push", self.desk / ".githooks" / "pre-push")
        _ = (self.desk / ".gitignore").write_text(".DS_Store\n")
        self.allowlist()
        _ = self.git("init", "-q", "-b", "main")
        # A file write, not git config: nothing here can reach another repository's config.
        with (self.desk / ".git" / "config").open("a") as f:
            _ = f.write("[core]\n\thooksPath = .githooks\n")

    def put(self, rel: str, text: str, root: Path | None = None) -> Path:
        p = (root or self.src) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        _ = p.write_text(text)
        return p

    def allowlist(self, body: str = "CLAUDE.md\tinstructions\nnotes\thand-written notes\n",
                  header: str | None = None) -> None:
        if header is None:
            header = f"# sub:\tmirror\n# src:\t{self.src}\n"
        _ = (self.desk / "ALLOWLIST").write_text(header + body)

    def answer(self, **answers: object) -> None:
        for name, value in answers.items():
            path = self.gh / f"{name}.json"
            if value is None:
                path.unlink(missing_ok=True)
            else:
                _ = path.write_text(json.dumps(value))

    def git(self, *args: str, at: Path | None = None) -> str:
        r = subprocess.run(
            [_need("git"), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
             "-c", "commit.gpgsign=false", "-C", str(at or self.desk), *args],
            capture_output=True, text=True, env=self.env,
        )
        assert r.returncode == 0, r.stderr
        return r.stdout.rstrip("\n")

    def commit(self, msg: str = "x") -> str:
        _ = self.git("add", "--", ".")
        _ = self.git("commit", "-q", "--allow-empty", "-m", msg)
        return self.git("rev-parse", "HEAD")

    def run(self, script: str, *args: str, stdin: str = "",
            env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [BASH, str(self.desk / script), *args], input=stdin, capture_output=True,
            text=True, errors="surrogateescape", env={**self.env, **(env or {})}, cwd=self.desk,
        )

    def sync(self, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        return self.run("bin/sync.sh", env=env)

    def check(self) -> subprocess.CompletedProcess[str]:
        return self.run("bin/check.sh")

    def push(self, url: str = URL) -> subprocess.CompletedProcess[str]:
        head = self.git("rev-parse", "HEAD")
        return self.run(".githooks/pre-push", "origin", url,
                        stdin=f"refs/heads/main {head} refs/heads/main {ZERO}\n")

    def synced(self) -> str:
        r = self.sync()
        assert r.returncode == 0, r.stderr
        return self.commit("sync")


@pytest.fixture
def kit(tmp_path: Path) -> Kit:
    return Kit(tmp_path)


def without_gitleaks(kit: Kit) -> dict[str, str]:
    for d in ("/usr/bin", "/bin"):
        if Path(d, "gitleaks").exists():
            pytest.skip(f"a real gitleaks in {d} cannot be hidden from PATH")
    bare = kit.tmp / "fakes-no-gitleaks"
    bare.mkdir()
    (bare / "gh").symlink_to(kit.fakes / "gh")
    return {"PATH": kit.env["PATH"].replace(str(kit.fakes), str(bare))}


# check.sh

def test_check_passes_a_synced_desk(kit: Kit):
    _ = kit.synced()
    r = kit.check()
    assert r.returncode == 0, r.stderr
    assert r.stderr == ""


def test_check_refuses_an_untracked_file(kit: Kit):
    _ = kit.synced()
    _ = kit.put("stray.txt", "x\n", kit.desk)
    r = kit.check()
    assert r.returncode == 1
    assert "not on ALLOWLIST (untracked): stray.txt" in r.stderr


def test_check_refuses_a_listed_path_absent_from_the_mirror(kit: Kit):
    _ = kit.synced()
    kit.allowlist("CLAUDE.md\tinstructions\nnotes\tnotes\nother\tnot synced yet\n")
    r = kit.check()
    assert r.returncode == 1
    assert "listed but absent from mirror/: other" in r.stderr


def test_check_refuses_a_gitignored_file_in_the_mirror(kit: Kit):
    _ = kit.synced()
    _ = (kit.desk / ".gitignore").write_text(".DS_Store\n*.tmp\n")
    _ = kit.put("mirror/notes/x.tmp", "x\n", kit.desk)
    r = kit.check()
    assert r.returncode == 1
    assert "gitignored under mirror/, so never backed up: mirror/notes/x.tmp" in r.stderr


def test_check_warns_without_hooks_path(kit: Kit):
    _ = kit.synced()
    cfg = kit.desk / ".git" / "config"
    _ = cfg.write_text(cfg.read_text().replace("\thooksPath = .githooks\n", ""))
    r = kit.check()
    assert r.returncode == 0
    assert "core.hooksPath is not .githooks" in r.stderr


BAD_BODIES = [
    ("no*tes\tr\n", "characters outside [A-Za-z0-9._/-]"),
    ("a b\tr\n", "characters outside [A-Za-z0-9._/-]"),
    ("a/../b\tr\n", "'..' component"),
    ("./notes\tr\n", "'.' component"),
    ("a/.git/b\tr\n", "'.git' component"),
    ("/notes\tr\n", "empty component"),
    ("notes\n", "notes has no reason"),
    ("notes\t  \n", "notes has no reason"),
    ("notes\tr\nnotes\tr\n", "duplicate notes"),
    ("notes\tr\nnotes/a.md\tr\n", "notes and notes/a.md nest"),
    ("notes\tr\n# excluded:\tnotes/deep\tr\n", "notes and notes/deep nest"),
    ("x.fragment.json\tr\n", "a .fragment. file needs a '# filter:' line"),
    ("# excluded:\tnotes\tr\n", "no entries"),
]


@pytest.mark.parametrize(("body", "why"), BAD_BODIES)
def test_check_refuses_a_malformed_allowlist(kit: Kit, body: str, why: str):
    kit.allowlist(body)
    r = kit.check()
    assert r.returncode == 2, r.stderr
    assert why in r.stderr


@pytest.mark.parametrize(("header", "why"), [
    ("# src:\t/x\n", "need exactly one '# sub:' line, found 0"),
    ("# sub:\tm\n# sub:\tn\n# src:\t/x\n", "need exactly one '# sub:' line, found 2"),
    ("# sub:\tm\n", "need exactly one '# src:' line, found 0"),
    ("# sub:\tm\n# src:\t/x\n# src:\t/y\n", "need exactly one '# src:' line, found 2"),
    ("# sub:\tm/n\n# src:\t/x\n", "bad mirror dir 'm/n'"),
    ("# sub:\tbin\n# src:\t/x\n", "mirror dir 'bin' is the desk's own"),
    ("# sub:\t.githooks\n# src:\t/x\n", "mirror dir '.githooks' is the desk's own"),
    ("# sub:\tBIN\n# src:\t/x\n", "mirror dir 'BIN' is the desk's own"),
    ("# sub:\tm\n# src:\t\n", "'# src:' is empty"),
])
def test_check_refuses_a_bad_header(kit: Kit, header: str, why: str):
    kit.allowlist(header=header)
    r = kit.check()
    assert r.returncode == 2, r.stderr
    assert why in r.stderr


# sync.sh

def test_sync_refuses_a_missing_live_path(kit: Kit):
    kit.allowlist("notes\tnotes\ngone\tnot there\n")
    r = kit.sync()
    assert r.returncode == 1
    assert f"missing in {kit.src.resolve()}: gone" in r.stderr
    assert not (kit.desk / "mirror").exists()


def test_sync_refuses_a_source_that_holds_the_desk(kit: Kit):
    kit.allowlist(header=f"# sub:\tmirror\n# src:\t{kit.tmp}\n", body="elsewhere\tnot the desk\n")
    r = kit.sync()
    assert r.returncode == 2
    assert f"source {kit.tmp.resolve()} overlaps the desk itself" in r.stderr


def test_sync_refuses_a_listed_path_that_reaches_the_desk(kit: Kit):
    (kit.src / "desk").symlink_to(kit.desk)
    kit.allowlist("notes\tnotes\ndesk\ta link to the desk\n")
    r = kit.sync()
    assert r.returncode == 2
    assert "ALLOWLIST: desk overlaps the desk itself" in r.stderr


def test_sync_refuses_a_symlink(kit: Kit):
    (kit.src / "notes" / "link").symlink_to("a.md")
    r = kit.sync()
    assert r.returncode == 2
    assert "symlink in a listed path" in r.stderr
    assert not (kit.desk / "mirror").exists()


def test_sync_refuses_a_nested_git_dir(kit: Kit):
    (kit.src / "notes" / "repo" / ".git").mkdir(parents=True)
    r = kit.sync()
    assert r.returncode == 2
    assert "git dir in a listed path" in r.stderr


def test_sync_refuses_a_never_list_name(kit: Kit):
    _ = kit.put("notes/.env", "X=1\n")
    r = kit.sync()
    assert r.returncode == 1
    assert "never-list: notes/.env" in r.stderr
    assert not (kit.desk / "mirror").exists()


def test_sync_refuses_a_secret_before_it_lands(kit: Kit):
    _ = kit.synced()
    _ = kit.put("notes/a.md", f"token {CANARY}\n")
    r = kit.sync()
    assert r.returncode == 1
    assert "leaks found" in r.stderr
    assert (kit.desk / "mirror" / "notes" / "a.md").read_text() == "a\n"


def test_sync_refuses_without_gitleaks(kit: Kit):
    r = kit.sync(env=without_gitleaks(kit))
    assert r.returncode == 3
    assert "gitleaks not installed" in r.stderr


ALLOW_ALL = "[extend]\nuseDefault = true\n[allowlist]\npaths = ['.*']\n"


def real_gitleaks(kit: Kit) -> dict[str, str]:
    real = kit.tmp / "real"
    real.mkdir()
    (real / "gitleaks").symlink_to(_need("gitleaks"))
    (real / "gh").symlink_to(kit.fakes / "gh")
    return {"PATH": kit.env["PATH"].replace(str(kit.fakes), str(real))}


def token() -> str:
    # Built at run time, so this file holds no token for a repository scan to find.
    return "ghp_" + word(36)


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_sync_refuses_a_secret_with_the_real_gitleaks(kit: Kit):
    _ = kit.put("notes/a.md", f"GITHUB_TOKEN={token()}\n")
    r = kit.sync(env=real_gitleaks(kit))
    assert r.returncode == 1, r.stderr
    assert not (kit.desk / "mirror").exists()


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_sync_ignores_gitleaks_config_from_the_environment(kit: Kit):
    allow_all = kit.tmp / "allow-all.toml"
    _ = allow_all.write_text(ALLOW_ALL)
    _ = kit.put("notes/a.md", f"GITHUB_TOKEN={token()}\n")
    r = kit.sync(env={**real_gitleaks(kit), "GITLEAKS_CONFIG": str(allow_all)})
    assert r.returncode == 1, r.stderr
    assert not (kit.desk / "mirror").exists()


@pytest.mark.parametrize("rel", ["x.svg", "x.pdf", "package-lock.json", f"{CANARY}.md", f"{CANARY}/n.md"])
def test_sync_refuses_a_secret_in_a_name_or_a_file_type_gitleaks_skips(kit: Kit, rel: str):
    _ = kit.put(f"notes/{rel}", "x\n" if CANARY in rel else f"{CANARY}\n")
    r = kit.sync()
    assert r.returncode == 1
    assert "leaks found: " in r.stderr
    assert "sync.sh: a secret in a name or a file, or a failed scan; nothing copied" in r.stderr
    assert CANARY not in r.stdout + r.stderr
    assert not (kit.desk / "mirror").exists()


@pytest.mark.parametrize(("tool", "args"), [("tail", "-c"), ("find", ". -print0")])
def test_sync_refuses_when_what_it_scans_cannot_be_read(kit: Kit, tool: str, args: str):
    fake = kit.fakes / tool
    _ = fake.write_text(f"""#!/bin/sh
case "$*" in "{args}"*) echo "fake {tool} failed" >&2; exit 1 ;; esac
exec {_need(tool)} "$@"
""")
    fake.chmod(0o755)
    r = kit.sync()
    assert r.returncode == 1
    assert f"fake {tool} failed" in r.stderr
    assert "or a failed scan; nothing copied" in r.stderr
    assert not (kit.desk / "mirror").exists()


def word(n: int) -> str:
    # No "f" or "u": gitleaks passes over a match that holds "false" or ends in "null", in any case.
    letters = "".join(c for c in string.ascii_letters if c not in "fFuU")
    return "".join(secrets.choice(letters + string.digits) for _ in range(n))


def anthropic_shape() -> str:
    # Its rule needs a space, a quote or a line end after the token, as most do.
    return "sk-ant-" + "api03-" + word(93) + "AA"


def sendgrid_shape() -> str:
    # Its rule needs the dots as well as the end.
    return "SG." + word(22) + "." + word(43)


def tf_password() -> str:
    # Its rule needs a .tf or .hcl name. Nine characters: too short for the generic rule, which needs none.
    return "{} = {}\n".format("password", json.dumps(word(9)))


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
@pytest.mark.parametrize("case", ["file name", "dir name", "dotted file name", "dotted dir name",
                                  "no final newline", "starts as a program", ".tf"])
def test_sync_reads_what_leaks_dir_skips_with_the_real_gitleaks(kit: Kit, case: str):
    secret = sendgrid_shape() if "dotted" in case else anthropic_shape()
    rel, text = {
        "file name": (f"{secret}.md", "x\n"),
        "dir name": (f"{secret}/n.md", "x\n"),
        "dotted file name": (f"old.{secret}.tar.gz", "x\n"),
        "dotted dir name": (f"{secret}.d/n.md", "x\n"),
        "no final newline": ("x.svg", "w " * ((512 - len(secret)) // 2) + secret),
        "starts as a program": ("x.svg", f"MZ\n{secret}\n"),
        ".tf": ("m.tf", tf_password()),
    }[case]
    _ = kit.put(f"notes/{rel}", text)
    r = kit.sync(env=real_gitleaks(kit))
    assert r.returncode == 1
    assert "leaks found: " in r.stderr
    assert secret not in r.stdout + r.stderr
    assert not (kit.desk / "mirror").exists()


def scan(kit: Kit, text: str, *names: str) -> subprocess.CompletedProcess[str]:
    """leaks_all on the text, after the names, with the real gitleaks."""
    listed = kit.tmp / "names"
    _ = listed.write_text("".join(f"{n}\0" for n in names))
    return subprocess.run([BASH, "-c", 'set -o pipefail; . bin/lib.sh; leaks_all cat "$1"', "scan", str(listed)],
                          input=text, capture_output=True, text=True, env={**kit.env, **real_gitleaks(kit)}, cwd=kit.desk)


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
@pytest.mark.parametrize("start", ["%PDF-1.4\n", *("x" * n + "CD001" * 8000 for n in range(5))],
                         ids=["pdf", *(f"disk image {n}" for n in range(5))])
def test_scan_reads_past_the_mark_of_a_skipped_type(kit: Kit, start: str):
    # A disk image's mark sits 32769 bytes in: one of the five puts it there.
    r = scan(kit, f"{start}\n{token()}\n")
    assert r.returncode == 1
    assert "leaks found: 1" in r.stderr


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_scan_cuts_a_long_list_of_names_between_names(kit: Kit):
    r = scan(kit, "", *(f"{anthropic_shape()}.md" for _ in range(1000)))
    assert r.returncode == 1
    assert "leaks found: 1000" in r.stderr


def glc_shape() -> str:
    return "glc" + "_" + word(20) + "/" + word(30)


def azure_shape() -> str:
    # Its rule takes a space or a line start before the token, not a slash.
    return word(3) + "8Q~" + word(15) + "." + word(17)


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_scan_reads_a_token_in_a_name_whatever_follows_it(kit: Kit):
    follows = [*(c for c in string.punctuation), " ", "\u00e9", ".tar.gz", "/n.md", "--b", ""]
    names = [f"d/{shape()}{end}{'x' if end else ''}" for shape in (anthropic_shape, sendgrid_shape, glc_shape, azure_shape)
             for end in follows]
    listed = kit.tmp / "each"
    # Every scan is a process: one shell loop over the names, printing those it passes.
    _ = listed.write_text("".join(f"{n}\0" for n in names))
    r = subprocess.run([BASH, "-c", """set -o pipefail; . bin/lib.sh
while IFS= read -r -d '' n; do leaks_all printf '%s\\0' "$n" </dev/null 2>/dev/null && printf 'passed: %s\\n' "$n"; done <"$1"
echo end""", "scan", str(listed)], capture_output=True, text=True, env={**kit.env, **real_gitleaks(kit)}, cwd=kit.desk)
    assert r.stdout == "end\n"


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_sync_does_not_read_one_file_as_the_value_of_another(kit: Kit):
    # Every file, so the order find lists them in does not matter.
    for path in [p for p in kit.src.rglob("*") if p.is_file()]:
        _ = path.write_text(f"{secrets.token_hex(20)}\nset the token:")
    r = kit.sync(env=real_gitleaks(kit))
    assert r.returncode == 0, r.stderr


@pytest.mark.parametrize("plant", [".gitleaksignore", ".gitleaks.toml"])
def test_check_refuses_an_ignored_gitleaks_config_in_the_desk(kit: Kit, plant: str):
    _ = kit.synced()
    with (kit.desk / ".git" / "info" / "exclude").open("a") as f:
        _ = f.write(f"{plant}\n")
    _ = (kit.desk / plant).write_text("x\n")
    r = kit.check()
    assert r.returncode == 1
    assert f"gitleaks config in the desk: {plant}" in r.stderr


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_push_ignores_gitleaks_config_from_the_environment(kit: Kit):
    allow_all = kit.tmp / "allow-all.toml"
    _ = allow_all.write_text(ALLOW_ALL)
    env = {**real_gitleaks(kit), "GITLEAKS_CONFIG": str(allow_all)}
    _ = kit.synced()
    _ = (kit.desk / "mirror" / "notes" / "a.md").write_text(f"GITHUB_TOKEN={token()}\n")
    head = kit.commit("by hand")
    # The planted config silences a scan that reads it.
    bare = subprocess.run([_need("gitleaks"), "git", str(kit.desk), "--no-banner"], capture_output=True,
                          text=True, env={**kit.env, **env}, cwd=kit.desk)
    assert bare.returncode == 0, bare.stderr
    r = kit.run(".githooks/pre-push", "origin", URL, stdin=f"refs/heads/main {head} refs/heads/main {ZERO}\n",
                env=env)
    assert r.returncode == 1
    assert "leaks found" in r.stderr


def test_a_second_sync_changes_nothing(kit: Kit):
    _ = kit.synced()
    r = kit.sync()
    assert r.returncode == 0, r.stderr
    assert kit.git("status", "--porcelain") == ""


def test_sync_mirrors_a_live_delete(kit: Kit):
    _ = kit.synced()
    (kit.src / "notes" / "deep" / "b.md").unlink()
    assert kit.sync().returncode == 0
    assert kit.git("status", "--porcelain") == " D mirror/notes/deep/b.md"


def test_restore_round_trip(kit: Kit):
    _ = kit.synced()
    restored = kit.tmp / "restored"
    _ = shutil.copytree(kit.desk / "mirror", restored)
    for path in ("CLAUDE.md", "notes"):
        r = subprocess.run(["diff", "-r", str(kit.src / path), str(restored / path)],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stdout


# pre-push

def test_push_passes_a_clean_desk(kit: Kit):
    _ = kit.synced()
    r = kit.push()
    assert r.returncode == 0, r.stderr


def test_push_calls_no_mktemp(kit: Kit):
    _ = kit.synced()
    mktemp = kit.fakes / "mktemp"
    _ = mktemp.write_text("#!/bin/sh\necho 'mktemp called' >&2\nexit 1\n")
    mktemp.chmod(0o755)
    r = kit.push()
    assert r.returncode == 0, r.stderr
    assert "mktemp called" not in r.stderr


def test_push_with_no_excluded_lines(kit: Kit):
    """Bash 3.2 with set -u aborts on an empty array expanded bare; the desk has no '# excluded:' line."""
    assert "# excluded:" not in (kit.desk / "ALLOWLIST").read_text()
    _ = kit.synced()
    r = kit.push()
    assert r.returncode == 0, r.stderr
    assert "unbound variable" not in r.stderr


def test_push_skips_history_of_a_path_moved_to_excluded(kit: Kit):
    _ = kit.put("old.md", "old\n")
    kit.allowlist("CLAUDE.md\tinstructions\nnotes\tnotes\nold.md\tretired\n")
    _ = kit.synced()
    kit.allowlist("CLAUDE.md\tinstructions\nnotes\tnotes\n# excluded:\told.md\tretired\n")
    r = kit.sync()
    assert r.returncode == 1
    assert "not on ALLOWLIST (tracked): mirror/old.md" in r.stderr
    _ = kit.commit("drop old.md")
    assert kit.check().returncode == 0
    r = kit.push()
    assert r.returncode == 0, r.stderr


@pytest.mark.parametrize("url", [
    "git@gitlab.com:o/desk.git",
    "https://github.com/o/desk/extra",
    "/srv/git/desk.git",
    "o/desk.git",
    "x/git@github.com:o/desk.git",
    "",
])
def test_push_refuses_a_remote_that_is_not_github(kit: Kit, url: str):
    _ = kit.synced()
    r = kit.push(url)
    assert r.returncode == 1
    assert "is not a GitHub repo; push refused" in r.stderr


@pytest.mark.parametrize("by_url", [False, True])
def test_push_does_not_print_a_refused_url(kit: Kit, by_url: bool):
    _ = kit.synced()
    secret = token()
    url = f"https://x:{secret}@github.com/o/desk.git"
    r = kit.run(".githooks/pre-push", url if by_url else "origin", url)
    assert r.returncode == 1
    assert "is not a GitHub repo; push refused" in r.stderr
    assert secret not in r.stdout + r.stderr


@pytest.mark.parametrize(("field", "value", "shown"), [
    ("visibility", "public", "public false false 0"),
    ("visibility", "internal", "internal false false 0"),
    ("fork", True, "private true false 0"),
    ("allow_forking", True, "private false true 0"),
    ("forks_count", 1, "private false false 1"),
])
def test_push_refuses_a_repo_that_is_not_private_and_closed(kit: Kit, field: str, value: object, shown: str):
    _ = kit.synced()
    kit.answer(repos_o_desk={**GOOD_GH["repos_o_desk"], field: value})
    r = kit.push()
    assert r.returncode == 1
    assert f"is '{shown}', not 'private false false 0'" in r.stderr


def test_push_allows_forking_on_a_personal_repo(kit: Kit):
    _ = kit.synced()
    kit.answer(repos_o_desk={**GOOD_GH["repos_o_desk"], "allow_forking": True, "owner": {"type": "User"}})
    r = kit.push()
    assert r.returncode == 0, r.stderr


@pytest.mark.parametrize(("field", "value", "shown"), [
    ("visibility", "public", "public false true 0"),
    ("forks_count", 1, "private false true 1"),
])
def test_push_refuses_a_personal_repo_that_is_not_private_and_closed(kit: Kit, field: str, value: object,
                                                                      shown: str):
    _ = kit.synced()
    kit.answer(repos_o_desk={**GOOD_GH["repos_o_desk"], "allow_forking": True, "owner": {"type": "User"},
                             field: value})
    r = kit.push()
    assert r.returncode == 1
    assert f"is '{shown}', not 'private false false 0'" in r.stderr


def test_push_refuses_deploy_keys(kit: Kit):
    _ = kit.synced()
    kit.answer(repos_o_desk_keys=[{"id": 1}])
    r = kit.push()
    assert r.returncode == 1
    assert "has '1' deploy keys, not 0" in r.stderr


def test_push_refuses_another_collaborator(kit: Kit):
    _ = kit.synced()
    kit.answer(repos_o_desk_collaborators=[{"login": "me"}, {"login": "other"}])
    r = kit.push()
    assert r.returncode == 1
    assert "collaborators are 'me,other', not only 'me'" in r.stderr


@pytest.mark.parametrize(("missing", "why"), [
    ("repos_o_desk", "is 'unreadable'"),
    ("repos_o_desk_keys", "has 'unreadable' deploy keys"),
    ("user", "not only 'unreadable'"),
    ("repos_o_desk_collaborators", "collaborators are 'unreadable'"),
])
def test_push_refuses_an_unreadable_answer(kit: Kit, missing: str, why: str):
    _ = kit.synced()
    kit.answer(**dict.fromkeys([missing]))
    r = kit.push()
    assert r.returncode == 1
    assert why in r.stderr


def added_then_removed(kit: Kit, rel: str, link: bool = False, text: str = "x\n") -> None:
    p = kit.desk / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if link:
        p.symlink_to("a.md")
    else:
        _ = p.write_text(text)
    _ = kit.commit("add")
    p.unlink()
    _ = kit.commit("remove")


@pytest.mark.parametrize(("rel", "link", "why"), [
    ("mirror/notes/.envrc", False, "never-list (pushed): mirror/notes/.envrc"),
    ("stray.txt", False, "not on ALLOWLIST (pushed): stray.txt"),
    ("mirror/notes/link", True, "link or gitlink (pushed): mirror/notes/link"),
])
def test_push_refuses_a_bad_path_anywhere_in_the_range(kit: Kit, rel: str, link: bool, why: str):
    _ = kit.synced()
    added_then_removed(kit, rel, link)
    assert kit.check().returncode == 0
    r = kit.push()
    assert r.returncode == 1
    assert why in r.stderr


@pytest.mark.parametrize(("rel", "link", "why"), [
    ("mirror/old/.env", False, "never-list (pushed): mirror/old/.env"),
    ("mirror/old/link", True, "link or gitlink (pushed): mirror/old/link"),
])
def test_push_refuses_a_bad_name_under_an_excluded_path(kit: Kit, rel: str, link: bool, why: str):
    kit.allowlist("CLAUDE.md\tinstructions\nnotes\tnotes\n# excluded:\told\tretired\n")
    _ = kit.synced()
    added_then_removed(kit, rel, link)
    assert kit.check().returncode == 0
    r = kit.push()
    assert r.returncode == 1
    assert why in r.stderr


def test_push_refuses_an_excluded_path_never_listed_in_the_range(kit: Kit):
    kit.allowlist("CLAUDE.md\tinstructions\nnotes\tnotes\n# excluded:\tprivate\tnot backed up\n")
    _ = kit.synced()
    added_then_removed(kit, "mirror/private/n.md")
    assert kit.check().returncode == 0
    r = kit.push()
    assert r.returncode == 1
    assert "not on ALLOWLIST (pushed): mirror/private/n.md" in r.stderr


def test_push_reads_the_root_commit(kit: Kit):
    _ = kit.put("stray.txt", "s\n", kit.desk)
    assert kit.sync().returncode == 1
    _ = kit.commit("root")
    (kit.desk / "stray.txt").unlink()
    _ = kit.commit("drop the stray")
    assert kit.check().returncode == 0
    r = kit.push()
    assert r.returncode == 1
    assert "not on ALLOWLIST (pushed): stray.txt" in r.stderr


def hide_root(kit: Kit) -> None:
    with (kit.desk / ".git" / "config").open("a") as f:
        _ = f.write("[log]\n\tshowRoot = false\n")


def test_push_scans_the_root_commit_when_git_log_hides_it(kit: Kit):
    _ = kit.put("notes/a.md", f"{GIT_ONLY}\n")
    _ = kit.synced()
    hide_root(kit)
    assert GIT_ONLY not in kit.git("log", "-p")
    r = kit.push()
    assert r.returncode == 1
    assert "leaks found: " in r.stderr


def test_push_reads_a_commit_made_before_the_allowlist_against_the_tip(kit: Kit):
    allowlist = kit.desk / "ALLOWLIST"
    body = allowlist.read_text()
    allowlist.unlink()
    _ = kit.commit("scripts first")
    _ = allowlist.write_text(body)
    _ = kit.synced()
    r = kit.push()
    assert r.returncode == 0, r.stderr


def test_push_refuses_a_stray_in_a_commit_made_before_the_allowlist(kit: Kit):
    allowlist = kit.desk / "ALLOWLIST"
    body = allowlist.read_text()
    allowlist.unlink()
    _ = kit.put("stray.txt", "s\n", kit.desk)
    _ = kit.commit("scripts first")
    (kit.desk / "stray.txt").unlink()
    _ = kit.commit("drop the stray")
    _ = allowlist.write_text(body)
    _ = kit.synced()
    r = kit.push()
    assert r.returncode == 1
    assert "not on ALLOWLIST (pushed): stray.txt" in r.stderr


def test_push_refuses_a_path_listed_and_dropped_inside_the_range(kit: Kit):
    _ = kit.synced()
    allowlist = kit.desk / "ALLOWLIST"
    body = allowlist.read_text()
    _ = allowlist.write_text(body + "private\tfor a moment\n")
    _ = kit.put("mirror/private/n.md", "n\n", kit.desk)
    _ = kit.commit("list and add")
    _ = allowlist.write_text(body)
    (kit.desk / "mirror" / "private" / "n.md").unlink()
    _ = kit.commit("drop both")
    assert kit.check().returncode == 0
    r = kit.push()
    assert r.returncode == 1
    assert "not listed or excluded in the pushed ALLOWLIST (pushed): mirror/private/n.md" in r.stderr


def old_merge_on_the_remote(kit: Kit) -> str:
    """A merge and a malformed ALLOWLIST, both already on the remote: neither is pushed again."""
    _ = kit.synced()
    good = (kit.desk / "ALLOWLIST").read_text()
    _ = (kit.desk / "ALLOWLIST").write_text(good + "bad*line\tx\n")
    _ = kit.commit("break")
    _ = (kit.desk / "ALLOWLIST").write_text(good)
    _ = kit.commit("mend")
    _ = kit.git("checkout", "-q", "-b", "side")
    _ = (kit.desk / "mirror" / "notes" / "s.md").write_text("s\n")
    _ = kit.commit("side")
    _ = kit.git("checkout", "-q", "main")
    _ = kit.git("merge", "-q", "--no-ff", "-m", "merge", "side")
    (kit.desk / "mirror" / "notes" / "s.md").unlink()
    old = kit.commit("drop side")
    _ = kit.git("update-ref", "refs/remotes/origin/main", old)
    return old


def test_push_of_a_new_branch_checks_only_what_the_remote_lacks(kit: Kit):
    _ = old_merge_on_the_remote(kit)
    _ = kit.put("notes/c.md", "c\n")
    head = kit.synced()
    r = kit.run(".githooks/pre-push", "origin", URL, stdin=f"refs/heads/feature {head} refs/heads/feature {ZERO}\n")
    assert r.returncode == 0, r.stderr
    # Pushed by URL, or run by hand with no remote, nothing names what is already there: the whole
    # history is checked.
    for remote in (URL, ""):
        r = kit.run(".githooks/pre-push", remote, URL, stdin=f"refs/heads/feature {head} refs/heads/feature {ZERO}\n")
        assert r.returncode == 1
        assert "a merge commit in" in r.stderr


def test_push_of_a_tag_on_pushed_history_passes(kit: Kit):
    _ = old_merge_on_the_remote(kit)
    _ = kit.git("tag", "v1")
    tag = kit.git("rev-parse", "v1")
    r = kit.run(".githooks/pre-push", "origin", URL, stdin=f"refs/tags/v1 {tag} refs/tags/v1 {ZERO}\n")
    assert r.returncode == 0, r.stderr


def test_push_refuses_an_annotated_tag(kit: Kit):
    _ = old_merge_on_the_remote(kit)
    _ = kit.git("tag", "-a", "v1", "-m", CANARY)
    tag = kit.git("rev-parse", "v1")
    r = kit.run(".githooks/pre-push", "origin", URL, stdin=f"refs/tags/v1 {tag} refs/tags/v1 {ZERO}\n")
    assert r.returncode == 1
    assert f"{tag} is not a commit" in r.stderr
    assert "refs/tags/v1" not in r.stderr


def test_push_updating_a_branch_checks_past_its_remote_tip_alone(kit: Kit):
    _ = old_merge_on_the_remote(kit)
    before_merge = kit.git("rev-parse", "side")
    _ = kit.put("notes/c.md", "c\n")
    head = kit.synced()
    r = kit.run(".githooks/pre-push", "origin", URL,
                stdin=f"refs/heads/feature {head} refs/heads/feature {before_merge}\n")
    assert r.returncode == 1
    assert "a merge commit in" in r.stderr


def test_push_updating_a_branch_ignores_a_stale_tracking_ref(kit: Kit):
    base = kit.synced()
    added_then_removed(kit, "stray.txt")
    head = kit.git("rev-parse", "HEAD")
    _ = kit.git("update-ref", "refs/remotes/origin/gone", head)
    r = kit.run(".githooks/pre-push", "origin", URL, stdin=f"refs/heads/main {head} refs/heads/main {base}\n")
    assert r.returncode == 1
    assert "not on ALLOWLIST (pushed): stray.txt" in r.stderr


def test_forced_update_over_an_unfetched_tip_ignores_a_stale_tracking_ref(kit: Kit):
    _ = kit.synced()
    added_then_removed(kit, "stray.txt")
    head = kit.git("rev-parse", "HEAD")
    _ = kit.git("update-ref", "refs/remotes/origin/gone", head)
    unfetched = "1" * 40
    r = kit.run(".githooks/pre-push", "origin", URL, stdin=f"refs/heads/main {head} refs/heads/main {unfetched}\n")
    assert r.returncode == 1
    assert "not on ALLOWLIST (pushed): stray.txt" in r.stderr


@pytest.mark.parametrize("args", [[], ["no-such-rev"]])
def test_range_hits_fails_when_rev_list_fails(kit: Kit, args: list[str]):
    head = kit.synced()
    r = subprocess.run([BASH, "-c", '. bin/lib.sh; range_hits "$@"', "range_hits", head, *args],
                       capture_output=True, text=True, env=kit.env, cwd=kit.desk)
    assert r.returncode == 1
    assert "range_hits: git rev-list" in r.stderr


def test_push_of_a_new_branch_still_checks_its_new_commits(kit: Kit):
    _ = old_merge_on_the_remote(kit)
    added_then_removed(kit, "stray.txt")
    head = kit.git("rev-parse", "HEAD")
    r = kit.run(".githooks/pre-push", "origin", URL, stdin=f"refs/heads/feature {head} refs/heads/feature {ZERO}\n")
    assert r.returncode == 1
    assert "not on ALLOWLIST (pushed): stray.txt" in r.stderr


def test_push_refuses_a_ref_that_is_not_a_commit(kit: Kit):
    _ = kit.synced()
    _ = (kit.desk / "mirror" / "notes" / "z.md").write_text(f"{CANARY}\n")
    _ = kit.git("add", "--", "mirror/notes/z.md")
    tree = kit.git("write-tree")
    _ = kit.git("rm", "-q", "--cached", "--", "mirror/notes/z.md")
    (kit.desk / "mirror" / "notes" / "z.md").unlink()
    _ = kit.git("tag", "t", tree)
    assert kit.check().returncode == 0
    r = kit.run(".githooks/pre-push", "origin", URL, stdin=f"refs/tags/t {tree} refs/tags/t {ZERO}\n")
    assert r.returncode == 1
    assert f"{tree} is not a commit" in r.stderr


def test_push_refuses_a_malformed_allowlist_anywhere_in_the_range(kit: Kit):
    _ = kit.synced()
    good = (kit.desk / "ALLOWLIST").read_text()
    _ = (kit.desk / "ALLOWLIST").write_text(good + "bad*line\tx\n")
    bad = kit.commit("break")
    _ = (kit.desk / "ALLOWLIST").write_text(good)
    _ = kit.commit("mend")
    assert kit.check().returncode == 0
    r = kit.push()
    assert r.returncode == 1
    assert f"ALLOWLIST malformed at {bad} (pushed)" in r.stderr


def test_push_scans_the_commit_a_replace_ref_hides(kit: Kit):
    _ = kit.synced()
    _ = (kit.desk / "mirror" / "notes" / "a.md").write_text(f"{CANARY}\n")
    head = kit.commit("by hand")
    clean = kit.git("commit-tree", f"{head}^^{{tree}}", "-p", f"{head}^", "-m", "clean")
    _ = kit.git("replace", head, clean)
    assert CANARY not in kit.git("log", "-p", "-1", head)
    r = kit.push()
    assert r.returncode == 1
    assert "leaks found" in r.stderr


def test_push_refuses_a_merge_commit(kit: Kit):
    _ = kit.synced()
    _ = kit.git("checkout", "-q", "-b", "side")
    _ = (kit.desk / "mirror" / "notes" / "s.md").write_text("s\n")
    _ = kit.commit("side")
    _ = kit.git("checkout", "-q", "main")
    _ = kit.git("merge", "-q", "--no-ff", "--no-commit", "side")
    _ = (kit.desk / "mirror" / "notes" / "m.md").write_text(f"{CANARY}\n")
    _ = kit.commit("merge")
    assert CANARY not in kit.git("log", "-p")
    assert kit.check().returncode == 0
    r = kit.push()
    assert r.returncode == 1
    assert "a merge commit in" in r.stderr


def test_push_refuses_a_secret_anywhere_in_the_range(kit: Kit):
    _ = kit.synced()
    added_then_removed(kit, "mirror/notes/b.md", text=f"{CANARY}\n")
    r = kit.push()
    assert r.returncode == 1
    assert "leaks found" in r.stderr


def hook(kit: Kit, base: str, ref: str = "refs/heads/main",
         env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    head = kit.git("rev-parse", "HEAD")
    return kit.run(".githooks/pre-push", "origin", URL, stdin=f"refs/heads/main {head} {ref} {base}\n", env=env)


def with_header(kit: Kit, line: str) -> None:
    """HEAD again, its commit object carrying one more header."""
    head, body = kit.git("cat-file", "commit", "HEAD").split("\n\n", 1)
    raw = kit.tmp / "commit"
    _ = raw.write_text(f"{head}\n{line}\n\n{body}\n")
    _ = kit.git("reset", "-q", "--soft", kit.git("hash-object", "-t", "commit", "-w", str(raw)))


def plant(kit: Kit, channel: str, secret: str) -> str:
    """Commit the secret in one channel of a push; returns the remote ref."""
    notes = kit.desk / "mirror" / "notes"
    files = {"file name": f"{secret}.md", "dir name": f"{secret}/n.md", ".svg": "x.svg", ".pdf": "x.pdf",
             "lock file": "package-lock.json"}
    if channel in files:
        _ = kit.put(files[channel], "x\n" if "name" in channel else f"{secret}\n", notes)
    elif channel == "rename":
        to = notes / f"{secret}.md"
        to.parent.mkdir(exist_ok=True)
        _ = (notes / "a.md").rename(to)
    _ = kit.git("add", "--", ".")
    who = {"author name": ("--author", f"{secret} <a@example.invalid>"), "author email": ("--author", f"a <{secret}@x>")}
    committer = {"committer name": ("-c", f"user.name={secret}"), "committer email": ("-c", f"user.email={secret}@x")}
    msg = {"subject": secret, "body": f"x\n\n{secret}"}.get(channel, "x")
    author = who.get(channel, ("--author", "a <a@example.invalid>"))
    _ = kit.git(*committer.get(channel, ()), "commit", "-q", "--allow-empty", *author, "-m", msg)
    if channel == "header":
        with_header(kit, f"note {secret}")
    return f"refs/heads/{secret}" if channel == "remote ref" else "refs/heads/main"


@pytest.mark.parametrize("channel", [
    "subject", "body", "author name", "author email", "committer name", "committer email", "header", "remote ref",
    "file name", "dir name", "rename", ".svg", ".pdf", "lock file",
])
def test_push_refuses_a_secret_outside_a_patch(kit: Kit, channel: str):
    base = kit.synced()
    ref = plant(kit, channel, CANARY)
    assert kit.check().returncode == 0
    r = hook(kit, base, ref)
    assert r.returncode == 1
    assert "leaks found: " in r.stderr
    assert "pre-push: a secret in a name, message or file of " in r.stderr
    assert CANARY not in r.stdout + r.stderr


@pytest.mark.parametrize("fails", ["--name-only", "--objects", "--batch="])
def test_push_refuses_when_what_it_scans_cannot_be_read(kit: Kit, fails: str):
    base = kit.synced()
    _ = kit.commit()
    assert hook(kit, base).returncode == 0
    fake = kit.fakes / "git"
    _ = fake.write_text(f"""#!/bin/sh
case " $*" in *" {fails}"*) echo "fake git: $1 failed" >&2; exit 1 ;; esac
exec {_need("git")} "$@"
""")
    fake.chmod(0o755)
    r = hook(kit, base)
    assert r.returncode == 1
    assert "or a failed scan; push refused" in r.stderr
    assert "leaks found: " not in r.stderr


@pytest.mark.parametrize("fails", ["--merges", "diff-tree"])
def test_push_refuses_when_what_it_checks_cannot_be_read(kit: Kit, fails: str):
    base = kit.synced()
    _ = kit.commit()
    fake = kit.fakes / "git"
    _ = fake.write_text(f"""#!/bin/sh
case " $*" in *" {fails}"*) echo "fake git: $1 failed" >&2; exit 1 ;; esac
exec {_need("git")} "$@"
""")
    fake.chmod(0o755)
    r = hook(kit, base)
    assert r.returncode == 1
    assert "fake git: " in r.stderr


@pytest.mark.parametrize("lost", ["mirror/notes/a.md", "ALLOWLIST"])
def test_push_refuses_a_diff_that_cannot_be_read(kit: Kit, lost: str):
    base = kit.synced()
    blob = kit.git("rev-parse", f"{base}:{lost}")
    if lost == "ALLOWLIST":
        # A commit with no list of its own is read against the tip's, so a list that cannot be read must refuse.
        _ = kit.put("mirror/notes/c.md", "c\n", kit.desk)
        _ = kit.commit()
    p = kit.desk / lost
    _ = p.write_text(p.read_text() + "# more\n")
    _ = kit.commit()
    assert hook(kit, base).returncode == 0
    (kit.desk / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
    r = hook(kit, base)
    assert r.returncode != 0
    assert blob in r.stderr


def test_push_refuses_a_never_list_name_under_a_dir_that_is_not_utf8(kit: Kit):
    base = kit.synced()
    blob = kit.git("rev-parse", "HEAD:mirror/notes/a.md")
    rel = "mirror/notes/f\udce9/.env"
    _ = kit.git("update-index", "--add", "--cacheinfo", f"100644,{blob},{rel}")
    _ = kit.git("commit", "-q", "-m", "add")
    _ = kit.git("update-index", "--force-remove", rel)
    _ = kit.git("commit", "-q", "-m", "remove")
    r = hook(kit, base, env={"LC_ALL": "en_US.UTF-8"})
    assert r.returncode == 1
    assert "never-list (pushed): mirror/notes/f" in r.stderr


def test_push_refuses_a_missing_blob(kit: Kit):
    base = kit.synced()
    _ = (kit.desk / "mirror" / "notes" / "a.md").write_text("more\n")
    _ = kit.commit()
    blob = kit.git("rev-parse", "HEAD:mirror/notes/a.md")
    (kit.desk / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
    r = hook(kit, base)
    assert r.returncode == 1
    assert "or a failed scan; push refused" in r.stderr


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
@pytest.mark.parametrize("channel", ["file name", "dir name", "rename", "author email", "committer email", "remote ref"])
@pytest.mark.parametrize("shape", [anthropic_shape, sendgrid_shape, glc_shape])
def test_push_refuses_a_name_that_holds_a_token_with_the_real_gitleaks(kit: Kit, channel: str, shape: Callable[[], str]):
    base = kit.synced()
    secret = shape()
    ref = plant(kit, channel, secret)
    r = hook(kit, base, ref + ".wip" if channel == "remote ref" else ref, env=real_gitleaks(kit))
    assert r.returncode == 1
    assert "leaks found: " in r.stderr
    assert secret not in r.stdout + r.stderr


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_push_reads_a_name_in_a_root_commit_that_git_log_hides(kit: Kit):
    assert kit.sync().returncode == 0
    _ = kit.put(f"mirror/notes/{anthropic_shape()}.md", "x\n", kit.desk)
    _ = kit.commit("root")
    hide_root(kit)
    r = hook(kit, ZERO, env=real_gitleaks(kit))
    assert r.returncode == 1
    assert "leaks found: " in r.stderr


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_push_keeps_the_rules_that_need_a_file_name(kit: Kit):
    base = kit.synced()
    _ = kit.put("mirror/notes/m.tf", tf_password(), kit.desk)
    _ = kit.commit()
    r = hook(kit, base, env=real_gitleaks(kit))
    assert r.returncode == 1
    assert "leaks found: " in r.stderr
    assert "a secret in a name, message or file" not in r.stderr


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_push_reads_a_file_renamed_to_a_name_a_rule_needs(kit: Kit):
    base = kit.synced()
    p = kit.put("mirror/notes/m.txt", tf_password(), kit.desk)
    _ = kit.commit()
    _ = p.rename(p.with_suffix(".tf"))
    _ = kit.commit()
    r = hook(kit, base, env=real_gitleaks(kit))
    assert r.returncode == 1
    assert "leaks found: " in r.stderr


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
@pytest.mark.parametrize("secret", [True, False])
def test_push_reads_a_name_that_is_not_utf8(kit: Kit, secret: bool):
    base = kit.synced()
    blob = kit.git("rev-parse", "HEAD:mirror/notes/a.md")
    name = f"f\udce9-{anthropic_shape() if secret else 'z'}.md"
    _ = kit.git("update-index", "--add", "--cacheinfo", f"100644,{blob},mirror/notes/{name}")
    _ = kit.git("commit", "-q", "-m", "x")
    r = hook(kit, base, env={**real_gitleaks(kit), "LC_ALL": "en_US.UTF-8"})
    assert r.returncode == (1 if secret else 0), r.stderr
    assert ("leaks found: " in r.stderr) == secret


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_push_does_not_read_one_file_as_the_value_of_another(kit: Kit):
    base = kit.synced()
    notes = kit.desk / "mirror" / "notes"
    _ = (notes / "a.md").write_text("set the token:")
    _ = (notes / "deep" / "b.md").write_text("internationalization words\n")
    _ = kit.commit()
    r = hook(kit, base, env=real_gitleaks(kit))
    assert r.returncode == 0, r.stderr


def test_push_scans_only_the_new_commits(kit: Kit):
    _ = kit.synced()
    added_then_removed(kit, "stray.txt")
    pushed = kit.git("rev-parse", "HEAD")
    _ = kit.put("notes/c.md", "c\n")
    head = kit.synced()
    r = kit.run(".githooks/pre-push", "origin", URL,
                stdin=f"refs/heads/main {head} refs/heads/main {pushed}\n")
    assert r.returncode == 0, r.stderr


def test_push_refuses_without_gitleaks(kit: Kit):
    _ = kit.synced()
    head = kit.git("rev-parse", "HEAD")
    r = kit.run(".githooks/pre-push", "origin", URL, env=without_gitleaks(kit),
                stdin=f"refs/heads/main {head} refs/heads/main {ZERO}\n")
    assert r.returncode == 3
    assert "gitleaks not installed; push refused" in r.stderr


# '# filter:'

SETTINGS = {
    "permissions": {"allow": ["Bash(ls:*)"], "deny": ["Bash(rm:*)"], "defaultMode": "auto"},
    "env": {"TOKEN_FILE": "/x"},
    "enabledPlugins": {"p@m": True},
    "hooks": {"PreToolUse": []},
    "statusLine": {"type": "command", "command": "x"},
    "attribution": {"commit": ""},
    "model": "m",
}
FILTERED = "CLAUDE.md\tinstructions\nsettings.fragment.json\tsafety wiring\n# filter:\tsettings.json\tclaude-settings\n"


def test_filter_stores_only_the_keys_that_grant_nothing(kit: Kit):
    _ = kit.put("settings.json", json.dumps(SETTINGS))
    kit.allowlist(FILTERED)
    _ = kit.synced()
    stored = json.loads((kit.desk / "mirror" / "settings.fragment.json").read_text())
    assert list(stored) == ["permissions", "hooks", "statusLine", "attribution"]
    assert stored["permissions"] == {"deny": ["Bash(rm:*)"]}
    assert not (kit.desk / "mirror" / "settings.json").exists()
    assert kit.push().returncode == 0


def test_filter_leaves_out_optional_keys_that_are_absent(kit: Kit):
    settings = {k: v for k, v in SETTINGS.items() if k not in ("statusLine", "attribution")}
    _ = kit.put("settings.json", json.dumps(settings))
    kit.allowlist(FILTERED)
    _ = kit.synced()
    stored = json.loads((kit.desk / "mirror" / "settings.fragment.json").read_text())
    assert list(stored) == ["permissions", "hooks"]


@pytest.mark.parametrize(("drop", "bad", "why"), [
    ("hooks", None, "lacks a required key"),
    ("permissions", None, "lacks a required key"),
    (None, ("permissions", {"deny": "Bash(rm:*)"}), "lacks a required key"),
    (None, ("statusLine", "x"), "statusLine or attribution is not an object"),
    (None, ("attribution", None), "statusLine or attribution is not an object"),
])
def test_filter_refuses_a_file_without_its_keys(kit: Kit, drop: str | None, bad: tuple[str, object] | None, why: str):
    settings = {k: v for k, v in SETTINGS.items() if k != drop}
    if bad:
        settings[bad[0]] = bad[1]
    _ = kit.put("settings.json", json.dumps(settings))
    kit.allowlist(FILTERED)
    r = kit.sync()
    assert r.returncode == 5, r.stderr
    assert why in r.stderr
    assert not (kit.desk / "mirror").exists()


def test_filter_reports_a_missing_live_file(kit: Kit):
    kit.allowlist(FILTERED)
    r = kit.sync()
    assert r.returncode == 1
    assert f"missing in {kit.src.resolve()}: settings.json" in r.stderr


def test_filter_binds_a_path_under_a_dir(kit: Kit):
    _ = kit.put("conf/settings.json", json.dumps(SETTINGS))
    kit.allowlist("CLAUDE.md\tx\nconf/settings.fragment.json\tx\n# filter:\tconf/settings.json\tclaude-settings\n")
    _ = kit.synced()
    assert (kit.desk / "mirror" / "conf" / "settings.fragment.json").exists()


@pytest.mark.parametrize(("body", "why"), [
    ("CLAUDE.md\tx\nsettings.fragment.json\tx\n# filter:\tsettings.json\tshell-out\n", "unknown filter 'shell-out'"),
    ("CLAUDE.md\tx\nsettings.fragment.json\tx\n# filter:\tsettings.json\n", "unknown filter ''"),
    ("CLAUDE.md\tx\n# filter:\tsettings.json\tclaude-settings\n", "needs a listed settings.fragment.json"),
    (FILTERED + "# filter:\tsettings.json\tclaude-settings\n", "second '# filter:' for settings.json"),
    (FILTERED + "settings.json\tthe whole file\n", "settings.json copies settings.json whole"),
    ("conf\tx\nconf.fragment\tx\n# filter:\tconf/settings.json\tclaude-settings\n", "conf copies conf/settings.json whole"),
    ("CLAUDE.md\tx\nsettings.fragment\tx\n# filter:\tsettings\tclaude-settings\n", "the name needs an extension"),
    ("CLAUDE.md\tx\n# filter:\t../settings.json\tclaude-settings\n", "'..' component"),
    ("CLAUDE.md\tx\nother.fragment.json\tx\n# filter:\tsettings.json\tclaude-settings\n", "other.fragment.json: a .fragment. file needs"),
])
def test_filter_refuses_a_bad_directive(kit: Kit, body: str, why: str):
    kit.allowlist(body)
    r = kit.check()
    assert r.returncode == 2, r.stderr
    assert why in r.stderr


def test_filter_refuses_a_live_file_inside_the_desk(kit: Kit):
    (kit.desk / "conf").mkdir()
    _ = (kit.desk / "conf" / "settings.json").write_text(json.dumps(SETTINGS))
    (kit.src / "conf").symlink_to(kit.desk / "conf")
    kit.allowlist("CLAUDE.md\tx\nconf/settings.fragment.json\tx\n# filter:\tconf/settings.json\tclaude-settings\n")
    r = kit.sync()
    assert r.returncode == 2
    assert "conf/settings.fragment.json overlaps the desk itself" in r.stderr


# '# watch:'

WATCHED = "CLAUDE.md\tx\nnotes\tx\n# watch:\tprojects/*/memory\n"


def test_watch_reports_an_unlisted_dir(kit: Kit):
    _ = kit.put("projects/new/memory/m.md", "m\n")
    kit.allowlist(WATCHED)
    r = kit.sync()
    assert r.returncode == 0, r.stderr
    assert "not on ALLOWLIST: projects/new/memory (vet it and list it, or add a '# excluded:' line)" in r.stderr
    assert not (kit.desk / "mirror" / "projects").exists()


@pytest.mark.parametrize("extra", [
    "projects/a/memory\tx\n",
    "# excluded:\tprojects/a/memory\tx\n",
    "projects/a\tx\n",
    "projects\tx\n",
])
def test_watch_is_silent_on_a_known_dir(kit: Kit, extra: str):
    _ = kit.put("projects/a/memory/m.md", "m\n")
    kit.allowlist(WATCHED + extra)
    r = kit.sync()
    assert r.returncode == 0, r.stderr
    assert "not on ALLOWLIST" not in r.stderr


def test_watch_skips_an_empty_dir_a_file_and_a_link(kit: Kit):
    (kit.src / "projects" / "empty" / "memory").mkdir(parents=True)
    _ = kit.put("projects/file/memory", "not a dir\n")
    (kit.src / "projects" / "link").mkdir()
    (kit.src / "projects" / "link" / "memory").symlink_to(kit.src / "notes")
    kit.allowlist(WATCHED)
    r = kit.sync()
    assert r.returncode == 0, r.stderr
    assert "not on ALLOWLIST" not in r.stderr


def test_watch_reports_each_dir_once(kit: Kit):
    for name in ("a", "b"):
        _ = kit.put(f"projects/{name}/memory/m.md", "m\n")
    kit.allowlist(WATCHED + "projects/a/memory\tx\n")
    r = kit.sync()
    assert r.stderr.count("not on ALLOWLIST: ") == 1
    assert "not on ALLOWLIST: projects/b/memory " in r.stderr


@pytest.mark.parametrize(("glob", "why"), [
    ("proj*/memory", "characters outside"),
    ("projects/**/memory", "characters outside"),
    ("../memory", "'..' component"),
    ("projects/*/.git", "'.git' component"),
    ("", "empty path"),
    ("/abs/*", "empty component"),
])
def test_watch_refuses_a_bad_glob(kit: Kit, glob: str, why: str):
    kit.allowlist(f"CLAUDE.md\tx\n# watch:\t{glob}\n")
    r = kit.check()
    assert r.returncode == 2, r.stderr
    assert f"watch {glob}: {why}" in r.stderr



# '# layout: nested'

NESTED = "# layout:\tnested\n"


def nested(tmp: Path, ignore: dict[str, str] | None = None, where: str = "todos/desk") -> Kit:
    """A desk at <proj>/<where>, its entries at the desk root, in a parent repo with the given files committed."""
    proj = tmp / "proj"
    proj.mkdir()
    kit = Kit(tmp, proj / where)
    _ = kit.git("init", "-q", "-b", "main", at=proj)
    _ = kit.put("README.md", "project\n", proj)
    for rel, text in (ignore if ignore is not None else {".gitignore": "todos/\n"}).items():
        _ = kit.put(rel, text, proj)
    _ = kit.git("add", "--", "README.md", *(ignore if ignore is not None else {".gitignore": ""}), at=proj)
    _ = kit.git("commit", "-q", "-m", "p", at=proj)
    kit.proj = proj
    kit.allowlist(body="notes\thand-written notes\nplan.md\tthe plan\n", header=NESTED)
    _ = kit.put("notes/a.md", "a\n", kit.desk)
    _ = kit.put("plan.md", "p\n", kit.desk)
    return kit


@pytest.mark.parametrize("ignore", [
    {".gitignore": "todos/\n"},
    {".gitignore": "todos/desk/\n"},
    {"todos/.gitignore": "desk/\n"},
])
def test_nested_desk_under_an_ignored_todos_passes(tmp_path: Path, ignore: dict[str, str]):
    kit = nested(tmp_path, ignore)
    _ = kit.commit()
    r = kit.check()
    assert r.returncode == 0, r.stderr
    assert kit.push().returncode == 0


def test_nested_desk_pushes_from_a_hook_environment(tmp_path: Path):
    kit = nested(tmp_path)
    head = kit.commit()
    r = kit.run(".githooks/pre-push", "origin", URL, env={"GIT_DIR": ".git"},
                stdin=f"refs/heads/main {head} refs/heads/main {ZERO}\n")
    assert r.returncode == 0, r.stderr


def test_nested_desk_refuses_sync(tmp_path: Path):
    kit = nested(tmp_path)
    r = kit.sync()
    assert r.returncode == 2
    assert "nested desk: edited in place, nothing to sync" in r.stderr


def nested_refusal(kit: Kit, why: str) -> None:
    _ = kit.commit()
    r = kit.check()
    assert r.returncode == 1, r.stderr
    assert why in r.stderr
    assert kit.push().returncode != 0


def test_nested_desk_refuses_an_info_exclude_rule(tmp_path: Path):
    kit = nested(tmp_path, {})
    _ = kit.put(".git/info/exclude", "todos/\n", kit.proj)
    nested_refusal(kit, "todos/desk is ignored by .git/info/exclude, not by a .gitignore the parent tracks")


def test_nested_desk_refuses_a_global_excludes_rule(tmp_path: Path):
    kit = nested(tmp_path, {})
    excludes = kit.put("excludes", "todos/\n", tmp_path)
    cfg = kit.put("gitconfig", f"[core]\n\texcludesFile = {excludes}\n", tmp_path)
    kit.env["GIT_CONFIG_GLOBAL"] = str(cfg)
    nested_refusal(kit, f"is ignored by {excludes}, not by a .gitignore the parent tracks")


def test_nested_desk_refuses_a_tracked_file_named_as_a_clone_setting(tmp_path: Path):
    kit = nested(tmp_path, {"ignore-rules": "todos/\n"})
    cfg = kit.put("gitconfig", f"[core]\n\texcludesFile = {kit.proj / 'ignore-rules'}\n", tmp_path)
    kit.env["GIT_CONFIG_GLOBAL"] = str(cfg)
    nested_refusal(kit, "ignore-rules, not by a .gitignore the parent tracks")


def test_nested_desk_reads_the_parent_with_the_parent_git(tmp_path: Path):
    """With the desk's GIT_DIR inherited, the desk's own tracked .gitignore would vouch for the parent's."""
    kit = nested(tmp_path, {})
    _ = kit.put(".gitignore", "todos/\n", kit.proj)
    _ = kit.commit()
    r = kit.run("bin/check.sh", env={"GIT_DIR": str(kit.desk / ".git")})
    assert r.returncode == 1, r.stderr
    assert "not by a .gitignore the parent tracks" in r.stderr


def test_nested_desk_refuses_an_untracked_gitignore(tmp_path: Path):
    kit = nested(tmp_path, {})
    _ = kit.put(".gitignore", "todos/\n", kit.proj)
    nested_refusal(kit, "todos/desk is ignored by .gitignore, not by a .gitignore the parent tracks")


def test_nested_desk_refuses_a_negated_rule(tmp_path: Path):
    kit = nested(tmp_path, {".gitignore": "todos/*\n!todos/desk/\n"})
    nested_refusal(kit, "the parent project does not ignore todos/desk")


def test_nested_desk_refuses_no_rule(tmp_path: Path):
    kit = nested(tmp_path, {})
    nested_refusal(kit, "the parent project does not ignore todos/desk")


def test_nested_desk_refuses_a_parent_that_tracks_files_in_it(tmp_path: Path):
    kit = nested(tmp_path)
    _ = kit.put("tracked.md", "t\n", kit.desk)
    # Committed before the desk was a repo, as when a project tracked the dir first.
    _ = (kit.desk / ".git").rename(kit.tmp / "desk.git")
    _ = kit.git("add", "-f", "--", "todos/desk/tracked.md", at=kit.proj)
    _ = kit.git("commit", "-q", "-m", "oops", at=kit.proj)
    _ = (kit.tmp / "desk.git").rename(kit.desk / ".git")
    (kit.desk / "tracked.md").unlink()
    nested_refusal(kit, "the parent project tracks files under todos/desk")


@pytest.mark.parametrize("where", ["notes/desk", "desk", "todos/sub/desk", "sub/todos/desk"])
def test_nested_desk_refuses_a_place_outside_todos(tmp_path: Path, where: str):
    kit = nested(tmp_path, {".gitignore": "/notes/\n/desk/\n/todos/\n/sub/\n"}, where)
    nested_refusal(kit, "nested desk: not at <project>/todos/<name> of a git project")


def test_nested_desk_refuses_a_parent_that_is_not_a_repo(tmp_path: Path):
    kit = Kit(tmp_path, tmp_path / "plain" / "todos" / "desk")
    kit.allowlist(body="plan.md\tthe plan\n", header=NESTED)
    _ = kit.put("plan.md", "p\n", kit.desk)
    nested_refusal(kit, "nested desk: not at <project>/todos/<name> of a git project")


def test_nested_desk_refuses_an_unlisted_file_and_reports_an_absent_one(tmp_path: Path):
    kit = nested(tmp_path)
    _ = kit.put("stray.md", "s\n", kit.desk)
    (kit.desk / "plan.md").unlink()
    r = kit.check()
    assert r.returncode == 1
    assert "not on ALLOWLIST (untracked): stray.md" in r.stderr
    assert "listed but absent from the desk: plan.md" in r.stderr


def test_check_refuses_a_committed_listed_file_gone_from_disk(tmp_path: Path):
    kit = nested(tmp_path)
    _ = kit.commit()
    (kit.desk / "plan.md").unlink()
    r = kit.check()
    assert r.returncode == 1
    assert "listed but absent from the desk: plan.md" in r.stderr


def test_nested_desk_refuses_a_gitignored_file(tmp_path: Path):
    kit = nested(tmp_path)
    _ = (kit.desk / ".gitignore").write_text(".DS_Store\n*.png\n")
    _ = kit.put("notes/x.png", "x\n", kit.desk)
    r = kit.check()
    assert r.returncode == 1
    assert "gitignored in the desk, so never backed up: notes/x.png" in r.stderr


@pytest.mark.parametrize(("rel", "link", "why"), [
    ("notes/.envrc", False, "never-list (pushed): notes/.envrc"),
    ("stray.txt", False, "not on ALLOWLIST (pushed): stray.txt"),
    ("notes/link", True, "link or gitlink (pushed): notes/link"),
])
def test_nested_push_refuses_a_bad_path_anywhere_in_the_range(tmp_path: Path, rel: str, link: bool, why: str):
    kit = nested(tmp_path)
    _ = kit.commit()
    added_then_removed(kit, rel, link)
    r = kit.push()
    assert r.returncode == 1
    assert why in r.stderr


@pytest.mark.parametrize(("body", "why"), [
    ("# sub:\tm\nplan.md\tx\n", "a nested desk is edited in place"),
    ("# src:\t/x\nplan.md\tx\n", "a nested desk is edited in place"),
    ("# watch:\tnotes/*\nplan.md\tx\n", "a nested desk is edited in place"),
    ("plan.fragment.md\tx\n# filter:\tplan.md\tclaude-settings\n", "a nested desk is edited in place"),
    ("notes/a.md\tx\n", "notes/a.md: a nested desk lists top-level entries only"),
    ("# excluded:\tnotes/old\tx\nplan.md\tx\n", "notes/old: a nested desk lists top-level entries only"),
    ("bin\tx\n", "bin is the desk's own file"),
    ("README.md\tx\n", "README.md is the desk's own file"),
    ("# layout:\tnested\nplan.md\tx\n", "more than one '# layout:' line"),
])
def test_nested_desk_refuses_a_sibling_directive_or_a_deep_path(tmp_path: Path, body: str, why: str):
    kit = nested(tmp_path)
    kit.allowlist(body=body, header=NESTED)
    r = kit.check()
    assert r.returncode == 2, r.stderr
    assert why in r.stderr


def test_an_unknown_layout_is_refused(kit: Kit):
    kit.allowlist(header=f"# layout:\tflat\n# sub:\tmirror\n# src:\t{kit.src}\n")
    r = kit.check()
    assert r.returncode == 2
    assert "unknown layout 'flat'" in r.stderr



# drift

def drift_lines(r: subprocess.CompletedProcess[str]) -> list[str]:
    return [line for line in r.stderr.splitlines() if line.startswith("drift")]


def checkout(tmp: Path, with_scripts: bool = True) -> Path:
    """A playbook checkout: a git repo holding the command file and, unless told not, scripts/desk."""
    pb = tmp / "pb"
    (pb / "commands" / "development").mkdir(parents=True)
    _ = (pb / "commands" / "development" / "pb-desk.md").write_text("command\n")
    if with_scripts:
        _ = shutil.copytree(SCRIPTS, pb / "scripts" / "desk")
    r = subprocess.run([_need("git"), "init", "-q", str(pb)], capture_output=True, text=True,
                       env={"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"})
    assert r.returncode == 0, r.stderr
    return pb


def link_command(kit: Kit, target: Path | str) -> None:
    commands = kit.tmp / "home" / ".claude" / "commands"
    commands.mkdir(parents=True)
    (commands / "pb-desk.md").symlink_to(target)
    del kit.env["PB_DESK_SRC"]


def test_drift_is_silent_when_the_scripts_match(kit: Kit):
    _ = kit.synced()
    r = kit.check()
    assert r.returncode == 0
    assert drift_lines(r) == []


@pytest.mark.parametrize("name", [*(p.name for p in SCRIPTS.glob("*.sh")), "pre-push"])
def test_drift_names_the_file_that_differs(kit: Kit, name: str):
    _ = kit.synced()
    src = kit.tmp / "src-desk"
    _ = shutil.copytree(SCRIPTS, src)
    with (src / name).open("a") as f:
        _ = f.write("#\n")
    r = kit.run("bin/check.sh", env={"PB_DESK_SRC": str(src)})
    assert r.returncode == 0
    mine = ".githooks/pre-push" if name == "pre-push" else f"bin/{name}"
    assert drift_lines(r) == [f"drift: {mine} differs from {src}/{name}"]


@pytest.mark.parametrize("relative", [False, True])
def test_drift_follows_the_installed_command_link(kit: Kit, relative: bool):
    _ = kit.synced()
    target = checkout(kit.tmp) / "commands" / "development" / "pb-desk.md"
    link_command(kit, Path("../../..") / target.relative_to(kit.tmp) if relative else target)
    with (kit.tmp / "pb" / "scripts" / "desk" / "lib.sh").open("a") as f:
        _ = f.write("#\n")
    r = kit.check()
    assert r.returncode == 0
    assert drift_lines(r) == [f"drift: bin/lib.sh differs from {kit.tmp}/pb/scripts/desk/lib.sh"]


NOT_CHECKED = "drift not checked: no playbook source (set PB_DESK_SRC to its scripts/desk)"


def test_drift_not_checked_without_a_source(kit: Kit):
    _ = kit.synced()
    del kit.env["PB_DESK_SRC"]
    r = kit.check()
    assert r.returncode == 0
    assert drift_lines(r) == [NOT_CHECKED]


def test_drift_not_checked_for_a_link_to_a_checkout_without_scripts(kit: Kit):
    _ = kit.synced()
    link_command(kit, checkout(kit.tmp, with_scripts=False) / "commands" / "development" / "pb-desk.md")
    r = kit.check()
    assert r.returncode == 0
    assert drift_lines(r) == [NOT_CHECKED]


def test_drift_not_checked_for_a_real_command_file(kit: Kit):
    _ = kit.synced()
    del kit.env["PB_DESK_SRC"]
    _ = kit.put(".claude/commands/pb-desk.md", "a private copy\n", kit.tmp / "home")
    r = kit.check()
    assert drift_lines(r) == [NOT_CHECKED]


def test_drift_ignores_a_source_dir_without_lib(kit: Kit):
    _ = kit.synced()
    (kit.tmp / "empty").mkdir()
    r = kit.run("bin/check.sh", env={"PB_DESK_SRC": str(kit.tmp / "empty")})
    assert r.returncode == 0
    assert drift_lines(r) == [NOT_CHECKED]


def test_drift_never_changes_the_exit_code(kit: Kit):
    _ = kit.put("stray.txt", "x\n", kit.desk)
    src = kit.tmp / "src-desk"
    _ = shutil.copytree(SCRIPTS, src)
    _ = (src / "sync.sh").write_text("changed\n")
    for env in ({"PB_DESK_SRC": str(src)}, {"PB_DESK_SRC": str(SCRIPTS)}, {"PB_DESK_SRC": ""}):
        r = kit.run("bin/check.sh", env=env)
        assert r.returncode == 1, (env, r.stderr)



# drill.sh

def drill(kit: Kit, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return kit.run("bin/drill.sh", env=env)


def snapshot(root: Path) -> dict[str, tuple[int, float]]:
    return {str(p.relative_to(root)): (p.lstat().st_size, p.lstat().st_mtime) for p in sorted(root.rglob("*"))}


def test_drill_passes_on_a_sibling_desk_and_writes_nothing(kit: Kit):
    _ = kit.synced()
    before = snapshot(kit.desk)
    r = drill(kit)
    assert r.returncode == 0, r.stdout
    assert "FAIL" not in r.stdout
    for item in ("a clean copy passes check.sh", "an untracked file", "a malformed ALLOWLIST line",
                 "a never-list name", "a symlink", "a gitlink", "a secret in drill.tf through sync.sh",
                 "a secret in drill.svg through sync.sh", "pre-push is wired"):
        assert f"ok    {item}" in r.stdout
    assert "By hand:" in r.stdout
    assert 'remove "$h"' in r.stdout
    assert "read it, scripts and hooks included" in r.stdout
    assert snapshot(kit.desk) == before


def test_drill_refuses_a_linked_worktree(kit: Kit, tmp_path: Path):
    _ = kit.synced()
    linked = tmp_path / "linked"
    _ = kit.git("worktree", "add", "-q", "--detach", str(linked))
    r = subprocess.run([BASH, str(linked / "bin" / "drill.sh")], capture_output=True, text=True, env=kit.env, cwd=linked)
    assert r.returncode == 3
    assert "run the drill in a full clone" in r.stderr
    assert kit.git("status", "--porcelain", at=linked) == ""


def test_drill_refuses_a_symlinked_git_dir(kit: Kit, tmp_path: Path):
    _ = kit.synced()
    _ = (kit.desk / ".git").rename(tmp_path / "gitdir")
    (kit.desk / ".git").symlink_to(tmp_path / "gitdir")
    r = drill(kit)
    assert r.returncode == 3
    assert "run the drill in a full clone" in r.stderr
    assert kit.git("status", "--porcelain") == ""


def test_drill_passes_on_a_nested_desk(tmp_path: Path):
    kit = nested(tmp_path)
    _ = kit.commit()
    r = drill(kit)
    assert r.returncode == 0, r.stdout
    assert "ok    sync.sh refuses a nested desk" in r.stdout
    assert "through sync.sh" not in r.stdout


def test_drill_names_each_item_a_disabled_check_lets_through(kit: Kit):
    _ = kit.synced()
    _ = (kit.desk / "bin" / "check.sh").write_text("#!/usr/bin/env bash\nexit 0\n")
    r = drill(kit)
    assert r.returncode == 1
    for item in ("an untracked file", "a malformed ALLOWLIST line", "a never-list name", "a symlink", "a gitlink"):
        assert f"FAIL  {item}: want rc" in r.stdout


@pytest.mark.parametrize("real", [False, pytest.param(True, marks=pytest.mark.skipif(
    shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here"))])
@pytest.mark.parametrize(("scan", "off", "caught", "missed"), [
    ('leaks dir "$stage"', 'true "$stage"', "drill.svg", "drill.tf"),
    ("| leaks_all find . -print0", "| cat >/dev/null", "drill.tf", "drill.svg"),
])
def test_drill_names_the_scan_that_sync_skips(kit: Kit, scan: str, off: str, caught: str, missed: str, real: bool):
    _ = kit.synced()
    sync = kit.desk / "bin" / "sync.sh"
    text = sync.read_text()
    assert text.count(scan) == 1
    _ = sync.write_text(text.replace(scan, off))
    r = drill(kit, env=real_gitleaks(kit) if real else None)
    assert r.returncode == 1
    assert f"FAIL  a secret in {missed} through sync.sh: it landed in mirror/" in r.stdout
    assert f"ok    a secret in {caught} through sync.sh" in r.stdout


def test_drill_names_an_unwired_hook(kit: Kit):
    _ = kit.synced()
    cfg = kit.desk / ".git" / "config"
    _ = cfg.write_text(cfg.read_text().replace("\thooksPath = .githooks\n", ""))
    r = drill(kit)
    assert r.returncode == 1
    assert "FAIL  pre-push is not wired: core.hooksPath 'unset'" in r.stdout


def test_drill_fails_its_baseline_on_a_desk_that_fails_check(kit: Kit):
    _ = kit.synced()
    _ = kit.put("stray.md", "s\n", kit.desk)
    r = drill(kit)
    assert r.returncode == 1
    assert "FAIL  a clean copy passes check.sh" in r.stdout


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_drill_canary_with_the_real_gitleaks(kit: Kit):
    _ = kit.synced()
    real = kit.tmp / "real"
    real.mkdir()
    (real / "gitleaks").symlink_to(_need("gitleaks"))
    r = drill(kit, env={"PATH": kit.env["PATH"].replace(str(kit.fakes), str(real))})
    for name in ("drill.tf", "drill.svg"):
        assert f"ok    a secret in {name} through sync.sh" in r.stdout, r.stdout


def test_drill_wants_the_message_as_well_as_the_rc(kit: Kit):
    _ = kit.synced()
    _ = (kit.desk / "bin" / "check.sh").write_text("#!/usr/bin/env bash\nexit 1\n")
    r = drill(kit)
    assert r.returncode == 1
    assert "FAIL  an untracked file: want rc 1 and 'not on ALLOWLIST (untracked): drill-stray', got rc 1" in r.stdout


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
@pytest.mark.parametrize("plant", ["attributes", "color"])
def test_push_sees_through_git_config(kit: Kit, plant: str):
    env = real_gitleaks(kit)
    _ = kit.synced()
    _ = (kit.desk / "mirror" / "notes" / "a.md").write_text(f"GITHUB_TOKEN={token()}\n")
    head = kit.commit("by hand")
    if plant == "attributes":
        _ = (kit.desk / ".git" / "info" / "attributes").write_text("* -diff\n")
    else:
        with (kit.desk / ".git" / "config").open("a") as f:
            _ = f.write("[color]\n\tui = always\n")
    bare = subprocess.run([_need("gitleaks"), "git", str(kit.desk), "--no-banner"], capture_output=True,
                          text=True, env={**kit.env, **env}, cwd=kit.desk)
    assert bare.returncode == 0, bare.stderr
    r = kit.run(".githooks/pre-push", "origin", URL, stdin=f"refs/heads/main {head} refs/heads/main {ZERO}\n",
                env=env)
    assert r.returncode == 1
    assert "leaks found" in r.stderr


@pytest.mark.skipif(shutil.which("gitleaks") is None, reason="the real gitleaks is not installed here")
def test_sync_ignores_gitleaks_allow(kit: Kit):
    _ = kit.put("notes/a.md", f"GITHUB_TOKEN={token()} # gitleaks:allow\n")
    r = kit.sync(env=real_gitleaks(kit))
    assert r.returncode == 1, r.stderr
    assert not (kit.desk / "mirror").exists()
