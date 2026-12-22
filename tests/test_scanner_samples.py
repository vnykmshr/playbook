"""Secret-scanner samples report where a finding is, never the finding."""
import re
from pathlib import Path

import md_read  # scripts/, on sys.path via conftest

ROOT = Path(__file__).resolve().parent.parent
SAFE = {
    r"gitleaks (git|dir|detect|protect)\b": r"--redact\b",
    r"trufflehog \w+ ": r"--json \| jq -c '\{DetectorName, Verified, SourceMetadata\}'$",
    r"git secrets --scan": r"2>&1 \| cut -d: -f1-3$",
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
