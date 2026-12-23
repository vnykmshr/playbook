"""The threat hunt's config-drift sweep flags what it names and prints no value from .env."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import md_read  # scripts/, on sys.path via conftest

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ["commands/reviews/pb-threat-hunt.md", "skills/pb-threat-hunt/references/methodology.md"]
WORKFLOW = "skills/pb-threat-hunt/workflows/threat-hunt.js"

TEMPLATE = b"""# settings
DEBUG=false
ENVIRONMENT=production
DB_PASSWORD=change_this
ADMIN_PASSWORD=
PORT=8080
API_KEY=
TLS_KEY=
TLS_CERT=
lower_key=x
BLANK=
DSN=
META=
S3_BUCKET=
GONE=1
EMPTIED=change_this
COMMENTED=change_this
NOTED= # set me
"""

# Every secret-bearing line holds the marker.
MARK = "zqx"
ENV = b"""export DEBUG = "True"  # zqx comment
ENVIRONMENT='development'
DB_PASSWORD=change_this
ADMIN_PASSWORD=admin
PORT=zqx9080
API_KEY=zqxfirst
API_KEY=zqxsecond
TLS_KEY="zqx begin
zqxQUOTEDbody=
zqx end"
TLS_CERT=zqx begin
zqxUNQUOTEDbody=
zqxUNQUOTED/+body==
lower_key=zqxlower
BLANK=
DSN=zqx://u:zqx@h/?a=b&c=d
META=zqx$(touch canary)`touch canary`.*[\\'"%s;|
S3_BUCKET = zqx spaced
EMPTIED=
COMMENTED= # zqx
NOTED=
zqx_token_as_a_key=zqx
zqx_other_key=changeme
123=zqx
zqx no equals sign
"""
FLAGS = {
    "DEBUG: debug on",
    "ENVIRONMENT: development",
    "DB_PASSWORD: template value",
    "ADMIN_PASSWORD: default value",
    "key not in .env.example: default value",
    "GONE: missing",
    "EMPTIED: empty",
    "COMMENTED: empty",
    "lines in .env without a template key: 8",
}


def drift_command(source: str) -> str:
    toks = md_read.tokens((ROOT / source).read_text(encoding="utf-8"))
    start = next(i for i, t in enumerate(toks) if t.type == "inline" and t.content.startswith("Config Drift"))
    return next(t.content for t in toks[start:] if t.type == "fence")


def run(source: str, cwd: Path, template: bytes | None, env: bytes | None) -> tuple[list[str], str]:
    for name, content in ((".env.example", template), (".env", env)):
        if content is not None:
            (cwd / name).write_bytes(content)
    r = subprocess.run(["bash", "-c", drift_command(source)], cwd=cwd, capture_output=True, timeout=30)
    out, err = r.stdout.decode("latin-1"), r.stderr.decode("latin-1")
    return out.splitlines(), out + err


@pytest.fixture(params=SOURCES)
def source(request):
    return request.param


@pytest.fixture(params=[ENV, ENV.replace(b"\n", b"\r\n"), ENV.replace(b"PORT=zqx", b"PORT=zqx\xff\xfe")],
                ids=["lf", "crlf", "not-utf8"])
def env(request):
    return request.param


def test_no_value_is_printed(source, env, tmp_path):
    _, printed = run(source, tmp_path, TEMPLATE, env)
    assert MARK not in printed
    assert not (tmp_path / "canary").exists()


def test_each_fault_is_flagged(source, env, tmp_path):
    lines, _ = run(source, tmp_path, TEMPLATE, env)
    assert sorted(lines) == sorted(FLAGS)


def test_a_clean_file_has_no_flags(source, tmp_path):
    lines, _ = run(source, tmp_path, b"A=x\nB=\n", b"A=zqx\nB=zqx\n")
    assert lines == ["lines in .env without a template key: 0"]


@pytest.mark.parametrize("template, env, missing", [
    (None, ENV, [".env.example"]),
    (TEMPLATE, None, [".env"]),
    (None, None, [".env.example", ".env"]),
], ids=["no-template", "no-env", "neither"])
def test_a_missing_file_is_named(source, template, env, missing, tmp_path):
    lines, printed = run(source, tmp_path, template, env)
    assert [line for line in lines if line.startswith("CANNOT READ")] == [f"CANNOT READ {m}" for m in missing]
    assert MARK not in printed


def test_both_copies_are_the_same():
    assert drift_command(SOURCES[0]) == drift_command(SOURCES[1])


def test_the_workflow_carries_the_rule():
    text = (ROOT / WORKFLOW).read_text(encoding="utf-8")
    item = re.search(r"'2\. Config drift.*?(?='3\. )", text, re.S).group(0)
    assert "Never print or return a value, a line, an error message or any other key name from .env" in item
    assert "diff .env" not in item


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
@pytest.mark.parametrize("ran, want", [(False, "NOT RUN"), (True, "0 findings|none")], ids=["not-run", "clean"])
def test_a_sweep_that_did_not_run_is_not_logged_as_clean(ran, want):
    text = (ROOT / WORKFLOW).read_text(encoding="utf-8")
    block = re.search(r"^if \(preHunt\) \{\n.*?^\}$", text, re.S | re.M).group(0)
    result = {"govulncheck": {"ran": ran, "findings": []}, "configDrift": {"ran": ran, "flags": []}, "supplyChain": {}}
    script = f"const log = console.log, preHunt = {json.dumps(result)}\n{block}"
    out = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=30, check=True).stdout
    vuln, drift = out.splitlines()[:2]
    first, last = (want.split("|") * 2)[:2]
    assert vuln == f"govulncheck: {first}" and drift == f"config drift flags: {last}"


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node")
def test_no_sweep_result_is_logged_as_not_run():
    text = (ROOT / WORKFLOW).read_text(encoding="utf-8")
    block = re.search(r"^if \(preHunt\) \{\n.*?^\}$", text, re.S | re.M).group(0)
    script = f"const log = console.log, preHunt = null\n{block}"
    out = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=30, check=True).stdout
    assert out == "pre-hunt sweeps: NOT RUN\n"
