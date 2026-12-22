"""Secret-scanner samples report where a finding is, never the finding."""
import random
import re
import shutil
import string
import subprocess
from pathlib import Path

import pytest

import md_read  # scripts/, on sys.path via conftest

ROOT = Path(__file__).resolve().parent.parent
SAFE = {
    r"gitleaks (git|dir|detect|protect)\b": r"--report-format json --report-path - \| jq -c '\.\[\] \| \{RuleID, File, StartLine, Commit\}'$",
    r"trufflehog \w+ ": r"--json \| jq -c '\{DetectorName, Verified\} \+ \(\.SourceMetadata\.Data\.Git \| \{commit, file, line\}\)'$",
    r"git secrets --scan": r'>/dev/null 2>&1 \|\| echo "[^"$`]*"$',
}


def scanner_lines() -> list[tuple[str, str]]:
    return [
        (str(p.relative_to(ROOT)), line.strip())
        for d in ("commands", "skills", "docs")
        for p in sorted((ROOT / d).rglob("*.md"))
        for t in md_read.tokens(p.read_text(encoding="utf-8"))
        if t.type == "fence"
        for line in t.content.splitlines()
        if any(re.match(cmd, line.strip()) for cmd in SAFE)
    ]


def test_scanner_samples_hide_the_finding():
    lines = scanner_lines()
    assert {c for c in SAFE for _, line in lines if re.match(c, line)} == set(SAFE), "a scanner sample is gone"
    bad = [f"{f}: {line}" for f, line in lines
           if not any(re.match(c, line) and re.search(ok, line) for c, ok in SAFE.items())]
    assert not bad, "Prints what it finds:\n  " + "\n  ".join(bad)


@pytest.mark.skipif(not (shutil.which("gitleaks") and shutil.which("jq")), reason="needs gitleaks and jq")
def test_gitleaks_samples_hide_a_neighbouring_secret(tmp_path):
    rng = random.SystemRandom()
    keys = ["ghp_" + "".join(rng.choices(string.ascii_letters + string.digits, k=36)) for _ in range(2)]
    (tmp_path / "conf.txt").write_text(f"export GITHUB_TOKEN={keys[0]} NPM_TOKEN={keys[1]}\n")
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    for args in (["init", "-q", "."], ["add", "conf.txt"], ["commit", "-q", "--no-verify", "-m", "one"]):
        subprocess.run([*git, *args], cwd=tmp_path, check=True, capture_output=True)
    samples = [line for _, line in scanner_lines() if line.startswith("gitleaks")]
    assert samples
    for sample in samples:
        r = subprocess.run(["bash", "-c", sample], cwd=tmp_path, capture_output=True, text=True, timeout=60)
        out = r.stdout + r.stderr
        assert not [k for k in keys if any(k[i:i + 5] in out for i in range(4, 36))], "part of a secret is printed"
        assert out.count("conf.txt") == 2, "a finding is missing"
