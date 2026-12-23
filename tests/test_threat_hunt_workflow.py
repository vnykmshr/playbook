"""The threat-hunt workflow, run in node with stub agents: no hit, pass or vote is lost in silence."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

WORKFLOW = Path(__file__).resolve().parent.parent / "skills/pb-threat-hunt/workflows/threat-hunt.js"

# Stubs follow the workflow API: a failed agent is null, and a pipeline stage gets (previous, item, index).
RUNNER = r"""
const [source, answers] = JSON.parse(require('fs').readFileSync(0, 'utf8'))
const logs = [], calls = []
const agent = async (prompt, opts) => { calls.push(opts.label); return answers[opts.label] ?? null }
const attempt = async f => { try { return await f() } catch { return null } }
const parallel = thunks => Promise.all(thunks.map(attempt))
const pipeline = (items, ...stages) => Promise.all(items.map((item, i) => attempt(async () => {
  let value = item
  for (const stage of stages) value = await stage(value, item, i)
  return value
})))
const AsyncFunction = (async () => {}).constructor
new AsyncFunction('agent', 'parallel', 'pipeline', 'phase', 'log', source.replace('export const meta', 'const meta'))(
  agent, parallel, pipeline, () => {}, m => logs.push(m)
).then(() => console.log(JSON.stringify({ logs, calls })))
"""

PASSES = ["url-path", "token-cookie-session", "parsing-deserialization", "crypto",
          "concurrency-race", "dangerous-stdlib", "websocket-sse"]
AUDITS = {"audit:url-canonicalization", "audit:header-trust-csp", "audit:token-auth", "audit:parser-dos-concurrency"}
HIT = {"passName": "a label the agent made up", "file": "a.go", "line": 1, "match": "m",
       "initialAssessment": "needs-review"}
FINDING = {"title": "Open redirect", "severity": "High", "location": "a.go:1", "decisionPath": "d",
           "exploitScenario": "e"}


def hunt(votes=(True, True, True), **overrides):
    """Run the workflow; a vote is True (real), False (refuted) or None (the agent failed)."""
    if shutil.which("node") is None:
        assert not os.environ.get("CI"), "node is missing in CI"
        pytest.skip("node not installed")
    answers = {f"search:{name}": {"hits": [HIT] * 3} for name in PASSES}
    answers |= {label: {"findings": []} for label in AUDITS}
    answers["audit:url-canonicalization"] = {"findings": [FINDING]}
    for label, vote in zip(("verify:tm", "verify:chain", "verify:fix"), votes):
        answers[label] = None if vote is None else {
            "finding": "reworded", "outcome": "Confirmed", "reasoning": "r", "isReal": vote}
    answers |= overrides
    run = subprocess.run(["node", "-e", RUNNER], input=json.dumps([WORKFLOW.read_text(), answers]),
                         capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout)


def test_every_pass_reaches_its_audit_whatever_name_the_agent_gives():
    assert AUDITS <= set(hunt()["calls"])


@pytest.mark.parametrize("label, name", [
    ("search:url-path", "URL and path manipulation"),
    ("search:crypto", "Cryptographic operations"),
    ("audit:token-auth", "Token, cookie, session, and auth boundaries"),
])
def test_a_failed_agent_is_named(label, name):
    warned = [line for line in hunt(**{label: None})["logs"] if "NOT RUN" in line and name in line]
    assert len(warned) == 1


def test_a_full_run_names_no_failed_pass():
    logs = hunt(**{"pre-hunt-sweeps": {
        "govulncheck": {"ran": True, "findings": [], "summary": ""},
        "configDrift": {"ran": True, "flags": [], "summary": ""},
        "supplyChain": {"actionsShaPinned": True, "goSumPresent": True, "summary": ""}}})["logs"]
    assert not [line for line in logs if "NOT RUN" in line]


@pytest.mark.parametrize("votes, heading", [
    ((True, True, True), "CONFIRMED"),
    ((True, True, False), "CONFIRMED"),
    ((True, True, None), "CONFIRMED"),
    ((True, False, False), "KILLED"),
    ((None, False, False), "KILLED"),
    ((False, False, False), "KILLED"),
    ((True, False, None), "UNVERIFIED"),
    ((True, None, None), "UNVERIFIED"),
    ((None, False, None), "UNVERIFIED"),
    ((None, None, None), "UNVERIFIED"),
])
def test_a_finding_is_listed_by_the_votes_cast(votes, heading):
    logs = hunt(votes=votes)["logs"]
    at = [i for i, line in enumerate(logs) if "Open redirect" in line]
    assert len(at) == 1, logs
    above = [line for line in logs[:at[0]] if line.startswith("===")]
    assert above[-1].startswith(f"=== {heading} FINDINGS")
