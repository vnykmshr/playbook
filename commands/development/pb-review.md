---
name: "pb-review"
title: "Automated Quality Gate"
summary: "Check your own finished change, then commit it"
category: "development"
difficulty: "beginner"
model_hint: "sonnet"
execution_pattern: "automatic"
related_commands: ['pb-start', 'pb-preferences', 'pb-commit', 'pb-pr']
last_reviewed: "2026-12-23"
version: "2.9.0"
version_notes: "v2.9.0: The sample defers a docs gap, not untested failure paths, and its commit has a subject only. No advice to read the file by hand in another tool; docs/using-with-other-tools.md covers it. Has a summary, shown where a tool lists commands. A finding that names a class sends a search for its siblings, and new tests run once without CI's marker filter."
breaking_changes: []
---
# Automated Quality Gate

**Resource Hint:** sonnet - Quality gate that applies your preferences, checks LLM trust boundaries, and auto-commits after code review.

Run this after you finish coding. System analyzes what you built, applies your established preferences, and commits if everything checks out. You get a report when done.

> **Note:** This is the fast quality gate in the `/pb-start` → code → `/pb-review` workflow. For deep, comprehensive project reviews, see `/pb-review-comprehensive`.

**Mindset:** Apply `/pb-preamble` thinking (state findings directly, do not soften them) and `/pb-design-rules` thinking (clarity and simplicity are review criteria, not style).

**Part of the ritual:** `/pb-start` → code → `/pb-review` (commits) → `/pb-pr`

Feedback is prose: what matters and why, not a diagnostic checklist.

**Tool-agnostic:** The quality gate principles (verify outcomes, check code quality, run tests, address feedback) work with any development tool. Claude Code users invoke as `/pb-review`. See [`/docs/using-with-other-tools.md`](../../docs/using-with-other-tools.md) for examples.

---

## Code Review Family

- **Use `/pb-review`** (YOU ARE HERE) for **fast quality gate** right after coding
- **Use `/pb-review-code`** for **deep review of a specific PR/commit**
- **Use `/pb-review-hygiene`** for **monthly codebase health check**
- **Use `/pb-review-tests`** for **monthly test suite quality check**

---

## How It Works

System analyzes your change (LOC, files, domains, complexity, criticality), determines review depth, and runs quality checks through your preferences (from `/pb-preferences`).

**Four outcomes:**

1. **Clean** - No issues found. Auto-commits and reports.
2. **Issues covered by preferences** - Preferences decide: auto-fix, auto-defer, or auto-accept. Then auto-commits.
3. **Ambiguous** - Issue doesn't fit your preferences, or new issue type. Asks you. Remembers your answer for next time.
4. **Loop detected** - Same issue flagged 3+ times across fix-review cycles. Stop auto-fixing. Surface to user: "This issue has come back 3 times. It may be a design problem, not a code problem. [describe the recurring issue]. Continuing to auto-fix risks masking the root cause." Escalate as a design question, not a code fix.

**Report-only (`--report-only`).** Run the same checks and report every finding, including the fixes outcome 2 would apply, but apply nothing and commit nothing. The validation gate below still runs, so a finding that fails its recheck is dropped, not reported. Nothing is asked or remembered: an ambiguous issue is listed for the caller, and critical findings come first rather than blocking. For a caller that rules on findings before any edit: `/pb-forge`'s Self-gate vet.

**Validation gate (before auto-fix).** Before auto-applying a code-mutating fix, re-read the cited code as a deliberate second look and confirm the issue actually holds. A false positive that reaches the auto-fix branch becomes an auto-committed wrong change; findings that fail the recheck are dropped, not fixed. This is a self-check, not independent verification - same context, so treat it as a first filter. Auto-defer and auto-accept need no gate; only code-mutating fixes do.

**Sweep the class.** When a finding names a class (a printed secret, a swallowed error, a status that is not the real state), search for its siblings before fixing the one found.

**New tests past the filter.** Where CI selects tests by marker, run the new ones once without the filter: an unmarked test drops out silently.

**Independent second pass (recommended).** The gate above is a self-check within one review; true independence comes from a separate reviewer that re-derives findings from scratch - Claude Code's `/code-review`, or a tool like `alibaba/open-code-review`. That's the adversarial-verification bet (find, then refute independently), and it catches what a same-context recheck can't. Run it after `/pb-review` commits. Distinct from `/pb-pr`, which is human peer review.

**Pre-check: Diff-aware flow mapping.** Before reviewing, system maps changed files to affected user flows. "This diff touches `auth/` and `email/` - affected flows: login, password reset, signup verification." This focuses review on what the change actually impacts, not the entire codebase. Any changed file deliberately left unreviewed is named with a reason - a silently dropped file is the failure mode worth surfacing. For multi-file changesets where coverage is itself the question, use `/pb-review-comprehensive`, which keeps an explicit coverage ledger.

**LLM trust boundary.** If changes include LLM-generated code (SQL, auth logic, security boundaries, data mutations), system flags for elevated scrutiny. LLM output is untrusted input - validate it at trust boundaries the same way you'd validate user input. Escalates to `/pb-review-code` or `/pb-security` if LLM-generated code touches security-critical paths.

**Critical-severity surfacing.** When a critical-severity finding is detected, system surfaces it individually - one issue at a time, not batched. Critical findings require explicit acknowledgment before proceeding. This prevents critical issues from getting lost in a list of suggestions.

**Commit message register.** Auto-drafted messages follow `~/.claude/CLAUDE.md` § GitHub Artifact Register.

---

## Examples

### Clean review (no issues)

```
/pb-review
✓ Analyzed: 30 LOC, 1 file, logging statement
✓ No issues found
✓ Committed: 3c8f9a2d
```

### Issues covered by preferences

```
/pb-review
✓ Analyzed: 250 LOC, 3 files, auth flow
✓ Depth: Standard

Issues found:

1. Email service is inline (architecture)
   Your preference: "Extract to service if possible"
   → Auto-fixing: extracting to separate service

2. Token expiration path doesn't handle cache failure (error handling)
   Your preference: "Error handling must be explicit"
   → Auto-fixing: adding explicit error handler

3. README does not mention the verification email (documentation)
   Your preference: "Defer docs gaps"
   → Auto-deferring: gap noted for later

✓ Ready to commit
✓ Committed: abc1234f
  feat(auth): add email verification with retry logic
```

### Ambiguous issue (asks you)

```
/pb-review
✓ Analyzed: 180 LOC, 2 files, retry logic
✓ Depth: Standard

⚠ Issue: Complex retry logic with 4 nested loops + 3 state machines

Your preference doesn't quite cover this. The code works, tests pass,
no logic errors. But it's clever-potentially hard to maintain.

Linus recommends: "This is too clever, simplify."

Two paths:
  A: Simplify (~2 hours, low risk, easier maintenance)
  B: Accept (~0 effort, higher maintenance burden later)

What's your call?
```

You pick A or B. System remembers for next time.

---

## Preferences

Setup once (`/pb-preferences --setup`, takes ~15 minutes). Answer questions about your values: architecture (always fix or threshold?), testing (require 80%+ coverage?), security (zero-tolerance?), performance (benchmark-driven?), etc.

During `/pb-review`, system matches each issue to your preference and decides. Only asks when genuinely ambiguous:

- **Preference doesn't cover it** - New issue type. You set the precedent, system remembers.
- **Borderline** - Coverage is exactly at your threshold. You decide.
- **Override needed** - Use `pb-review --override` for edge cases.

---

## When to Use

- **After coding:** `/pb-review` - primary use case
- **After fixing feedback:** `/pb-review` again, then the independent pass again on the fixes alone, from the commit before them: a same-context recheck misses what the fix introduced (`/pb-forge` Self-gate, Re-review)
- **Manual commit control:** `pb-review --no-auto-commit` to review the message first
- **Findings for a vet:** `pb-review --report-only` changes nothing

---

## Related Commands

- `/pb-start` - Begin work (sets scope signal)
- `/pb-preferences` - Set your decision rules once
- `/pb-commit` - Usually automatic, but can be manual if you prefer
- `/pb-pr` - Peer review (next step after commit)

---

*Fast quality gate. Preferences decide. You handle the edge cases.*
