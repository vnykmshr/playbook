---
name: "pb-ship"
title: "Ship Focus Area to Production"
category: "development"
difficulty: "advanced"
model_hint: "sonnet"
execution_pattern: "sequential"
related_commands: ['pb-cycle', 'pb-pr', 'pb-release', 'pb-review-hygiene', 'pb-deployment']
last_reviewed: "2026-12-24"
version: "1.4.0"
version_notes: "v1.4.0: CI is read on this commit, by /pb-release Step 2.3's check, not from the newest runs. Where CI runs only on the PR, Step 4.5 is the gate; where it never runs on a PR, the merge commit is. Step 4.5 also reads the runs `gh pr checks` leaves out, and needs one that tests. Every versioned release but XS/S-tier runs the Full Suite. The Escape Hatch also runs the type check. A hotfix runs one relevant review in an approved PR (working alone, your own review stands in for the approval), and the next release runs the Full Suite; a tagged one follows /pb-release's Hotfix Release, on a branch from the last tag."
breaking_changes: []
---
# Ship Focus Area to Production

Complete a focus area through comprehensive review, PR creation, peer review, merge, release, and verification. This is the full journey from "code complete" to "in production."

**Mindset:** This command embodies `/pb-preamble` thinking (challenge readiness assumptions, surface risks directly) and `/pb-design-rules` thinking (verify Clarity, Robustness, Simplicity before shipping).

Ship when ready, not when tired. Every review step is an opportunity to find issues - embrace them.

**Resource Hint:** sonnet - review orchestration and release coordination

---

## When to Use This Command

- **Focus area complete** - Feature/fix is code-complete, ready for final review
- **Release candidate** - Preparing a version for production
- **End of sprint** - Shipping accumulated work
- **Milestone delivery** - Completing a planned deliverable

---

## The Ship Workflow

```
PHASE 1              PHASE 2                PHASE 3           PHASE 4              PHASE 5
FOUNDATION           SPECIALIZED REVIEWS    FINAL GATE        PR & PEER REVIEW     MERGE & RELEASE
│                    │                      │                 │                    │
├─ Quality gates     ├─ /pb-review-docs     ├─ /pb-preflight  ├─ /pb-pr            ├─ Merge PR
│  (lint,test,type)  │  (REQUIRED)          │  (wiring)       │                    │
│                    │                      │                 ├─ Peer review       ├─ /pb-release
├─ /pb-cycle         ├─ /pb-review-hygiene  ├─ /pb-release    │  (/pb-review-code) │  Phase 2-3
│  (self-review)     │  (code + project)    │  Phase 1        │                    │  (tag, deploy)
│                    │                      │  (readiness)    ├─ Address feedback  │
└─ Release artifacts │                      │                 │                    └─ Summarize
   (CHANGELOG etc)   │                      └─ Ship decision  └─ Approved sign-off
                     │                         (go/no-go)
                     ├─ /pb-review-tests
                     │  (coverage)
                     │
                     ├─ /pb-security
                     │  (vulnerabilities)
                     │
                     └─ /pb-logging
                        (standards)
```

---

## Release Type Quick Reference

| Release Type | Phase 1 | Phase 2 | Phase 3 (preflight + readiness) | Phase 4-5 |
|--------------|---------|---------|---------|-----------|
| Versioned (vX.Y.Z) | Full + Artifacts | `/pb-review-docs` + Full Suite | Required | Required |
| XS/S-tier versioned | Full + Artifacts | `/pb-review-docs` only; + Full Suite after a hotfix | Step 3.2's Go/No-Go | Required |
| Hotfix or trivial (typo) | Quality gates | One relevant review | Skip | Escape Hatch; a tagged hotfix starts at `/pb-release`'s Hotfix Release |

**Key rule:** Any release that will be tagged (vX.Y.Z) requires CHANGELOG verification. Every rule on this page for a versioned or tagged release leaves out a tagged hotfix.

---

## Phase 1: Foundation

Establish a clean baseline before specialized reviews.

### Step 1.1: Run Quality Gates

```bash
# Run all quality checks
make lint        # or: npm run lint / ruff check
make typecheck   # or: npm run typecheck / mypy
make test        # or: npm test / pytest
```

**Checkpoint:** All gates must pass before proceeding. Fix failures now, not later.

### Step 1.2: Verify CI Status (If Configured)

If the project has CI configured, verify it passes before proceeding. CI on this commit: `/pb-release` Step 2.3's CI check; no output is not green. With no PR open yet there may be no run: say so and go on, and Step 4.5 is the gate.

```bash
# Check PR-specific CI status (if PR already exists)
gh pr checks [PR-NUMBER]
```

**CI Verification Checklist:**
- [ ] CI on this commit is passing, or has no run before the PR
- [ ] No flaky test failures (if failures, investigate root cause)

**Non-negotiable:** If CI is configured for the project, it MUST pass before shipping. Do not proceed with "it was passing yesterday" or "it's just a flaky test." Fix the CI first.

**No CI configured?** Skip this step, but consider adding CI as a follow-up task (`/pb-review-hygiene`).

### Step 1.3: Basic Self-Review

Run `/pb-cycle` for a quick self-review:

- [ ] No debug code (console.log, print statements)
- [ ] No commented-out code
- [ ] No hardcoded secrets or credentials
- [ ] No TODO/FIXME for critical items
- [ ] Changes match the intended scope

### Step 1.4: Release Artifacts Check

**Required for any versioned release (vX.Y.Z):**

```bash
# Verify CHANGELOG has entry for this version
grep -E "## \[v?X\.Y\.Z\]" CHANGELOG.md docs/CHANGELOG.md 2>/dev/null

# Verify version tag doesn't already exist
git tag -l "vX.Y.Z"

# Check version in package files (if applicable)
# For Go: no version file typically
# For Node: grep version package.json
# For Python: grep version pyproject.toml
```

**Release Artifacts Checklist:**
- [ ] CHANGELOG.md has entry for this version with date
- [ ] All changes documented in CHANGELOG (Added, Changed, Fixed, Removed)
- [ ] Version links added at bottom of CHANGELOG
- [ ] Version number updated in package files (if applicable)
- [ ] Release notes drafted (can use CHANGELOG entry)

**This check is NOT optional for versioned releases.**

---

## Phase 2: Specialized Reviews

Run reviews based on release type. Track issues found and address them before moving to the next.

### Minimum Required (ALL versioned releases)

**Step 2.1: Documentation Review (REQUIRED)**

Run `/pb-review-docs`:

- [ ] CHANGELOG.md updated with this version's entry
- [ ] README accurate (installation, usage examples)
- [ ] API docs updated (if applicable)
- [ ] Code comments meaningful (not obvious)
- [ ] Migration guide updated (if breaking changes)

**Do not proceed without completing this review for versioned releases.**

### Full Suite (when the Release Type table names it)

**Step 2.2: Code Quality Review**

Run `/pb-review-hygiene`, the periodic health check, here before a release:

- [ ] Code patterns are consistent
- [ ] No duplication (DRY)
- [ ] No AI-generated bloat
- [ ] Naming conventions followed
- [ ] Complexity is justified

**Address issues before proceeding.**

**Step 2.3: Project Hygiene Review**

The same `/pb-review-hygiene` run covers:

- [ ] Dependencies up to date
- [ ] No dead code or unused modules
- [ ] CI/CD pipeline healthy
- [ ] Configuration is clean
- [ ] No stale files

**Address issues before proceeding.**

**Step 2.4: Test Coverage Review**

Run `/pb-review-tests`:

- [ ] Critical paths have coverage
- [ ] Edge cases tested
- [ ] No flaky tests
- [ ] Test quality is good (not just coverage %)
- [ ] Integration tests for key flows

**Address issues before proceeding.**

**Step 2.5: Security Review**

Run `/pb-security`:

- [ ] No secrets in code
- [ ] Input validation at boundaries
- [ ] SQL injection prevention
- [ ] XSS/CSRF protection (if applicable)
- [ ] Dependencies scanned for vulnerabilities
- [ ] Auth/authz properly implemented

**Address CRITICAL/HIGH issues before proceeding. Document deferred items.**

**Step 2.6: Logging Review (Optional)**

Run `/pb-logging` if backend/API changes:

- [ ] Structured logging used
- [ ] No secrets in logs
- [ ] Appropriate log levels
- [ ] Request tracing in place
- [ ] Error context preserved

### Issue Tracking Template

Create or update `todos/ship-review-YYYY-MM-DD.md`:

```markdown
# Ship Review: [Feature/Focus Area]
**Date:** YYYY-MM-DD
**Branch:** [branch-name]
**Version:** vX.Y.Z

## Release Artifacts
- [ ] CHANGELOG.md updated
- [ ] Version links added
- [ ] Release notes drafted

## Issues Found

### From pb-review-docs (REQUIRED)
| # | Issue | Severity | Status |
|---|-------|----------|--------|
| 1 | [description] | HIGH/MED/LOW | FIXED/DEFERRED |

### From pb-review-hygiene
| # | Issue | Severity | Status |
|---|-------|----------|--------|

[... other sections ...]

## Summary
- Total issues: X
- Critical: X (must fix)
- High: X (should fix)
- Medium: X (address if time)
- Low: X (defer)
- Fixed: X
- Deferred: X (with rationale)
```

---

## Phase 3: Final Gate

Run `/pb-preflight` first. It is the wiring check (rollback, secrets, whether the real URL serves), and its Step 0 scopes the gate to your surface, so a static site is not graded against a service checklist. Then the readiness review below.

### Step 3.1: Release Readiness Review

Run `/pb-release` Phase 1 (Readiness Gate), as its "Run from `/pb-ship`" line says:

This is the senior engineer final gate. Review with fresh eyes:

- [ ] Release checklist complete
- [ ] Code is production-ready
- [ ] All CRITICAL/HIGH issues addressed
- [ ] Deferred items documented with rationale
- [ ] Rollback plan exists

### Step 3.2: Ship Decision

**Go/No-Go Checklist:**

- [ ] All quality gates pass
- [ ] **CI passes** (if configured; at Step 4.5 when nothing runs before the PR) ← REQUIRED
- [ ] All CRITICAL issues fixed
- [ ] All HIGH issues fixed (or explicitly deferred with approval)
- [ ] **CHANGELOG.md updated with this version's entry** ← REQUIRED
- [ ] **Version links added to CHANGELOG** ← REQUIRED
- [ ] Documentation is accurate
- [ ] Team is aware of the release
- [ ] Rollback plan tested

**Decision:** GO / NO-GO

If NO-GO, document blockers and return to appropriate phase.

---

## Phase 4: PR & Peer Review

### Step 4.1: Create Pull Request

Run `/pb-pr`. Body register follows the global rule (see `~/.claude/CLAUDE.md` § GitHub Artifact Register). `/pb-pr` selects the size-tier template based on file count and concern count. For a ship-scope PR (multi-concern by definition), the sectioned form usually applies. Check the drafted title and body against the register before opening:

```bash
gh pr create --title "<type>(<scope>): brief description" --body "$(cat <<'EOF'
## Summary
<1-3 bullets: what shipped and why>

## Changes
<key technical changes, grouped logically>

## Test Plan
<specific verification steps; edge cases>
EOF
)"
```

Ship review status (release artifacts, hygiene, tests, security, docs) belongs in the local `todos/ship-review-*.md` artifact, not in the PR body. Reviewers don't need a status checklist re-stated. They read the diff and the linked review docs if needed.

### Step 4.2: Request Peer Review

Run `/pb-review-code` on the PR; `/code-review` adds an independent pass:

```bash
# Get the diff for context
gh pr diff [PR-NUMBER]

# Or review specific files
gh pr view [PR-NUMBER] --json files
```

**Review scope:** Focus reviewer attention on:
1. Logic correctness
2. Edge cases
3. Security implications
4. Performance concerns
5. Maintainability

### Step 4.3: Submit Feedback

Add review findings as PR comments:

```markdown
## Review Feedback

### Must Address (Blocking)
- [ ] [Issue 1 with file:line reference]
- [ ] [Issue 2 with file:line reference]

### Should Address (Non-blocking)
- [ ] [Suggestion 1]
- [ ] [Suggestion 2]

### Notes
- [Observation or question]
```

### Step 4.4: Address Feedback & Iterate

For each feedback item:

1. **Address** - Fix the issue
2. **Respond** - Comment explaining the fix or decision
3. **Re-request** - Ask for re-review

```bash
# After addressing feedback (NEVER use git add -A or git add .)
git add <specific files>
git status                  # verify what's staged
git diff --staged           # review staged changes
git commit -m "fix(<scope>): <one-line WHY of the fix>"
git push

# Re-request review
gh pr ready [PR-NUMBER]
```

Commit messages here follow the global rule (see `~/.claude/CLAUDE.md` § GitHub Artifact Register): subject line by default; body only when the WHY is non-obvious. Check the drafted subject against it before committing. Avoid generic `"address review feedback"` subjects; cite the actual fix.

### Step 4.5: Get Approved Sign-Off

**Approval criteria:**
- All blocking items addressed
- Reviewer explicitly approves
- The CI gate below passes on the final commit, or moves to the merge commit

```bash
# Every check passed or was skipped - DO NOT merge with failing CI
gh pr checks [PR-NUMBER]
gh pr status
```

**CI Gate:** Read `gh pr checks` and `/pb-release` Step 2.3's CI check, there with `sha=$(gh pr view [PR-NUMBER] --json headRefOid -q .headRefOid)`. Each lists failures the other leaves out.
- **Both green** (at least one that tests passed, the rest passed or skipped): the gate passes.
- **Pending, or waiting for approval:** do what Step 2.3's table says, then read both again. **Any failure:** fix it, push, read both again; re-run a cancelled run. Never dismiss it as flaky.
- **Nothing that tests ran, or all skipped:** just pushed: wait. CI that does not report to GitHub: read it there. No CI tests this PR: the gate moves to Step 2.3's check on the merge commit, before any tag or deploy. If the merge itself deploys, run Step 1.1's gates on the PR head first.

**Approval comment template:**

```markdown
## Approved

- [x] Code quality verified
- [x] Security considerations reviewed
- [x] Test coverage adequate
- [x] Documentation accurate
- [x] CHANGELOG updated
- [x] Ready for production

LGTM - Ship it!
```

---

## Phase 5: Merge & Release

### Step 5.0: Bisectable Commit Splitting (Large Changes)

For changes touching >3 files across >1 concern, split into bisectable commits before push. This makes `git bisect` useful and rollbacks surgical. See `/pb-commit` for the full splitting guide.

**Quick reference - dependency order:**
1. Infrastructure/config (migrations, dependencies)
2. Data/models + tests (data layer with tests together)
3. Logic/controllers/UI (application code)
4. Versioning (VERSION, CHANGELOG last)

Skip this step for single-concern changes or small (<50 LOC) changes.

### Step 5.1: Merge PR

Run Step 4.5's CI gate once more, then merge:

```bash
# Squash merge (recommended for clean history)
gh pr merge [PR-NUMBER] --squash --delete-branch

# Or merge commit if preserving history matters
gh pr merge [PR-NUMBER] --merge --delete-branch
```

**Note:** If your repository has branch protection rules requiring CI to pass, the merge will be blocked automatically. If not, enforce this discipline manually.

### Step 5.2: Release and Verify

Run `/pb-release` Phase 2-3: it tags only after its Step 2.3 CI check on the merge commit, creates the release, deploys (its Step 3.1 runs `/pb-deployment`) and verifies.

### Step 5.3: Release Summary

Update `todos/ship-review-YYYY-MM-DD.md`:

```markdown
## Release Summary

**Version:** vX.Y.Z
**Released:** YYYY-MM-DD HH:MM
**PR:** #[number]
**Commit:** [hash]

### What Shipped
- [Feature/fix 1]
- [Feature/fix 2]

### Review Stats
- Reviews completed: N
- Issues found: X
- Issues fixed: X
- Issues deferred: X

### Verification
- Health check: PASS
- Smoke tests: PASS
- Monitoring: NOMINAL

### Notes
- [Any observations, learnings, or follow-ups]

### Next Steps
- [ ] Watch period done (`/pb-release` Step 3.3)
- [ ] [Any follow-up tasks]
```

---

## Escape Hatch: Trivial Changes and Hotfixes

For genuinely trivial changes (typo fix, comment update, README tweak) and every hotfix:

```bash
# Phase 1: Foundation (still required). A tagged hotfix starts at /pb-release's Hotfix Release
make lint && make typecheck && make test

# Phase 2: ONE relevant review, the first that fits
# /pb-security (if security, auth or data touched)
# /pb-review-code (if code or config touched)
# /pb-review-docs (if docs touched)

# Phase 3: Skip

# Phase 4: PR (streamlined)
/pb-pr
# Quick peer review and approval (working alone: your own review stands in)
# CI gate: Step 4.5

# Phase 5: Ship (a tagged hotfix: go back to the Hotfix Release, which tags before it merges)
gh pr merge --squash --delete-branch
git checkout main && git pull
# CI green on the merge commit: /pb-release Step 2.3's CI check
make deploy
```

**IMPORTANT: Apart from a hotfix, this escape hatch is NOT for versioned releases.**

Any other release that will be tagged (vX.Y.Z) requires:
1. Phase 1 **including Release Artifacts Check**
2. The Phase 2 reviews and the Phase 3 check its row in the Release Type table names
3. Full Phase 4-5

The escape hatch is for:
- Fixing a typo in documentation
- Updating a comment
- Minor config tweaks
- Hotfixes

**NOT for** (a hotfix, `/pb-guide` section 0, is exempt):
- Any logic change
- Any new functionality
- Any test changes
- Any configuration changes
- Anything touching security, auth, or data
- **Any versioned release (vX.Y.Z)**

---

## Parallel Reviews (Advanced)

For faster shipping, some reviews can run in parallel:

```
Sequential (dependencies):
  pb-review-docs (REQUIRED FIRST) → pb-review-hygiene

Parallel (independent):
  ├─ pb-review-tests
  ├─ pb-security
  └─ pb-logging

Sequential (needs stable code):
  All above → pb-release (Phase 1: Readiness Gate)
```

---

## Troubleshooting

### Review found too many issues

- **Prioritize:** CRITICAL > HIGH > MEDIUM > LOW
- **Timebox:** Set a limit for fixes this session
- **Defer wisely:** Document deferred items with rationale
- **Don't ship debt:** If CRITICAL issues remain, don't ship

### PR feedback cycle taking too long

- **Scope PRs smaller:** Break into multiple PRs
- **Front-load reviews:** Self-review thoroughly before PR
- **Communicate:** Align on expectations with reviewer

### Release verification failed

- **Rollback immediately:** If critical
- **Investigate:** Check logs, recent changes
- **Hotfix or disable:** Choose based on severity
- **Run /pb-incident:** If production impact

### Forgot to update CHANGELOG

If discovered after merge but before tag:
```bash
# Update CHANGELOG on main
git checkout main && git pull
# Edit CHANGELOG.md
git add CHANGELOG.md && git commit -m "docs: add vX.Y.Z changelog entry"
git push
# Then proceed with tagging
```

If discovered after tag:
```bash
# Update CHANGELOG and create patch release or amend release notes
gh release edit vX.Y.Z --notes "..."
```

---

## Related Commands

- `/pb-cycle` - Self-review and peer review before shipping
- `/pb-pr` - Create pull request for review
- `/pb-release` - Detailed release tagging and notes
- `/pb-review-hygiene` - Code and project health review
- `/pb-deployment` - Deployment strategies and verification

---

## Checklist Summary

```
PHASE 1: FOUNDATION
[ ] Quality gates pass (lint, typecheck, test)
[ ] CI passes (if configured), or has no run before the PR
[ ] Basic self-review complete (/pb-cycle)
[ ] Release artifacts verified (CHANGELOG, version)

PHASE 2: SPECIALIZED REVIEWS (mark skipped what the release type skips)
[ ] /pb-review-docs - REQUIRED for versioned releases
[ ] /pb-review-hygiene - code quality
[ ] /pb-review-hygiene - project health
[ ] /pb-review-tests - test coverage
[ ] /pb-security - vulnerabilities
[ ] /pb-logging - logging standards (optional)

PHASE 3: FINAL GATE
[ ] /pb-preflight - wiring check
[ ] /pb-release Phase 1 - readiness gate (senior sign-off)
[ ] CHANGELOG.md verified
[ ] Ship decision: GO

PHASE 4: PR & PEER REVIEW
[ ] PR created (/pb-pr)
[ ] Peer review complete
[ ] Feedback addressed
[ ] Approved sign-off received
[ ] CI gate passes on final commit, or moves to the merge commit (Step 4.5) ← REQUIRED

PHASE 5: MERGE & RELEASE
[ ] CI gate read once more (Step 4.5)
[ ] PR merged
[ ] /pb-release Phase 2-3 - version, tag, GitHub release, deploy, verify
[ ] Summary documented
```

---

*Ship with confidence. Every review is a gift. Never skip CHANGELOG. Never merge with red CI.*
