---
name: "pb-release"
title: "Release to Production"
category: "deployment"
difficulty: "advanced"
model_hint: "sonnet"
execution_pattern: "sequential"
related_commands: ['pb-deployment', 'pb-ship', 'pb-pr', 'pb-review-hygiene']
last_reviewed: "2026-12-24"
version: "1.7.0"
version_notes: "v1.7.0: Step 1.2 reads CI on this commit, by Step 2.3's check. The flow diagram names the steps the body has. Says what a project with no service runs in Phase 3. A security line in the notes says what is enforced, never what is deferred. The sign-off lines name the review commands; one ship skipped is marked skipped. With no service, Step 3.3 ends when /pb-preflight 6.2 says. Run from /pb-ship before the PR is open, CI waits for ship's Step 4.5. Step 2.3's CI check also reads CI outside GitHub Actions, and runs before the deploy dispatch. A skipped run no longer stands in for an earlier one, and a deploy alone is not green. If main moves, CI is read again. A hotfix goes through /pb-ship's Escape Hatch into main; its tag holds what production runs plus the fix, or all of main as a regular release if the user picks that."
breaking_changes: []
---
# Release to Production

Orchestrate a production release: readiness gate, version management, deployment trigger, and verification. This is the central command for shipping releases.

**Mindset:** This command embodies `/pb-preamble` thinking (challenge readiness assumptions, surface risks directly) and `/pb-design-rules` thinking (verify Robustness, verify Clarity, ensure systems fail loudly not silently).

Don't hide issues to seem "ready." Surface risks directly. A delayed release beats a broken release.

**Resource Hint:** sonnet - release orchestration, versioning, and tagging

---

## When to Use This Command

- Shipping a versioned release (vX.Y.Z)
- After `/pb-ship` completes review phases
- Production deployment with full ceremony
- Hotfix releases (streamlined path available)

---

## Release Flow Overview

```
Phase 1: READINESS GATE          Phase 2: VERSION & TAG         Phase 3: DEPLOY & VERIFY
│                                │                              │
├─ 1.1 Quality gates             ├─ 2.1 CHANGELOG verified      ├─ 3.1 Deploy (/pb-deployment)
├─ 1.2 CI on this commit         ├─ 2.2 Version bumped          ├─ 3.2 Verification
├─ 1.3 Readiness checklist       ├─ 2.3 CI check, then the tag  ├─ 3.3 Monitor period
└─ 1.4 Final sign-off            └─ 2.4 GitHub release          ├─ 3.4 Release summary
                                                                └─ 3.5 Release retention
```

Run from `/pb-ship`: a review ship ran satisfies its sign-off line, one its release type skips is marked skipped, never ticked, and everything else runs. With no PR open and no run yet, CI waits for ship's Step 4.5.

**No service** (a library, a CLI, a docs corpus): the tag or the publish is the deploy, so skip `make deploy`, the health check, metrics and logs. Step 3.2 is installing or opening the released version from where users get it.

---

## Phase 1: Readiness Gate

Verify the codebase is release-ready. This absorbs what was previously `/pb-review-prerelease`.

### Step 1.1: Quality Gates

```bash
# Run all quality checks
make lint        # Linting passes
make typecheck   # Type checking passes
make test        # All tests pass
```

**All gates must pass. No exceptions.**

### Step 1.2: CI Verification

CI on this commit: Step 2.3's CI check; no output is not green.

```bash
# All checks must be green
gh pr checks [PR_NUMBER]  # If PR-based release
```

**Checklist:**
- [ ] CI pipeline passing
- [ ] All required checks green
- [ ] No flaky test failures (investigate if any)

### Step 1.3: Release Readiness Checklist

Review with senior engineer perspective:

**Code Quality:**
- [ ] No debug code (console.log, print statements)
- [ ] No commented-out code
- [ ] No hardcoded secrets or credentials
- [ ] No TODO/FIXME for critical items
- [ ] Code patterns consistent
- [ ] No unnecessary complexity
- [ ] Go, tag v2 or later: the module path in `go.mod` ends in `/vN` for the tag's major (`grep '^module' go.mod`)

**Security:**
- [ ] No secrets in code (environment variables used)
- [ ] Input validation at system boundaries
- [ ] SQL queries parameterized
- [ ] Dependencies scanned for vulnerabilities
- [ ] Auth/authz properly implemented

**Testing:**
- [ ] Critical paths have test coverage
- [ ] Edge cases tested
- [ ] No flaky tests
- [ ] Integration tests for key flows

**Documentation:**
- [ ] README accurate (installation, usage)
- [ ] API docs updated (if applicable)
- [ ] Migration guide updated (if breaking changes)

**Infrastructure:**
- [ ] Docker images use specific versions (not `latest`)
- [ ] Health checks configured
- [ ] Rollback plan documented and tested

### Step 1.4: Final Sign-off

```markdown
## Release Readiness Sign-off

**Version:** vX.Y.Z
**Date:** YYYY-MM-DD
**Engineer:** [name]

### Verification
- [ ] Quality gates pass
- [ ] CI green
- [ ] Code quality reviewed (`/pb-review-hygiene`)
- [ ] Security reviewed (`/pb-security`)
- [ ] Tests adequate (`/pb-review-tests`)
- [ ] Docs accurate (`/pb-review-docs`)
- [ ] Rollback plan ready

### Known Issues (if any)
- [Issue description] - [Severity] - [Mitigation]

### Decision: GO / NO-GO

Signed: _______________
```

**If NO-GO:** Document blockers, return to development, re-run `/pb-cycle`.

---

## Phase 2: Version & Tag

### Step 2.1: Verify CHANGELOG

```bash
# Check CHANGELOG has entry for this version
grep -E "## \[v?X\.Y\.Z\]" CHANGELOG.md

# Verify entry has required sections
# - Added, Changed, Fixed, Removed (as applicable)
# - Date
# - Version links at bottom
```

**CHANGELOG checklist:**
- [ ] Version entry exists with date
- [ ] All changes documented
- [ ] Each entry is true of `git diff <last-tag>..HEAD`; one the diff does not show is cut or reduced to the behaviour it shows
- [ ] Version links added at bottom
- [ ] Format follows Keep a Changelog

### Step 2.2: Bump Version (If Not Already)

**Version bump heuristic:** LOC is a starting signal, not a decision rule.

| Signal | Suggests | Override when... |
|--------|----------|------------------|
| < 50 LOC, no new behavior | Patch (X.Y.**Z**) | Security fix changes API behavior → minor or major |
| >= 50 LOC or new behavior | Minor (X.**Y**.0) | Only internal refactor → patch |
| Breaking API/behavior change | Major (**X**.0.0) | Always major, regardless of LOC |

Security fixes, API contract changes, and behavioral changes override the LOC heuristic. When in doubt, ask: "Would an existing consumer need to change anything?" If yes, it's at least minor.

```bash
# Update version in package files
# Node.js
npm version X.Y.Z --no-git-tag-version

# Python (pyproject.toml)
# Edit version = "X.Y.Z"

# Go (typically no version file)
# Update in relevant constants if needed
```

### Step 2.3: Create Git Tag

If a deploy workflow can be dispatched by hand, the block runs it on main after the CI check and checks its run before tagging: the tag then publishes a build already seen working. `--ref` takes a branch, not a SHA, so the check filters by `--commit`: wait until it prints `success`. It prints an empty line while the run is queued or running, and keeps doing so if main moved past your pull: pull again and start over from the CI check.

```bash
# Ensure on main branch with latest
git checkout main
git pull origin main

# Verify clean state
git status  # Should be clean

# CI check on this exact commit, pushed first (full SHA: a short one lists nothing). Read it by the table below.
sha=$(git rev-parse HEAD)
gh run list --commit "${sha:?}" --limit 1000 --json workflowDatabaseId,workflowName,event,createdAt,status,conclusion -q 'group_by([.workflowDatabaseId, .event]) | map(max_by([.conclusion != "skipped", .createdAt])) | .[] | "\(if .conclusion == "" then .status else .conclusion end) \(.workflowName)"'
gh api --paginate "repos/{owner}/{repo}/commits/${sha:?}/check-runs?per_page=100" -q '.check_runs[] | select(.app.slug != "github-actions") | "\(.conclusion // .status) \(.name)"'
gh api --paginate "repos/{owner}/{repo}/commits/${sha:?}/status?per_page=100" -q '.statuses[] | "\(.state) \(.context)"'

# Deploy dispatch, if the workflow takes one (deploy.yml stands for its file name)
gh workflow run deploy.yml --ref main
gh run list --workflow deploy.yml --event workflow_dispatch --commit "$(git rev-parse HEAD)" --json conclusion -q '.[0].conclusion'

# Create annotated tag
git tag -a vX.Y.Z -m "vX.Y.Z - <name>"   # the release title, or vX.Y.Z when unnamed

# Push tag
git push origin vX.Y.Z
```

The CI check prints each workflow's newest run per event, a skipped one only if no other ran, then the checks and statuses of CI outside GitHub Actions. Every line counts:

| Prints | Do |
|---|---|
| At least one `success` from a run that tests, the rest `success`, `skipped` or `neutral` | Green: go on |
| `queued`, `in_progress`, `pending`, `requested` | Wait, then read again |
| `action_required` | A workflow run: a maintainer approves it. Another app's check: open it and do what it asks |
| `waiting` | A job needs an environment approval; if it deploys, only once every other line passes |
| `No commit found` | Push the commit: waiting will not help |
| Nothing, or only `skipped`, `neutral` or a `success` that tests nothing | Not green. Just pushed: wait. CI that does not report to GitHub: read it there. No CI covers this commit: run Step 1.1's gates on it and record that in the sign-off |
| Anything else, or a command error | Red: tag and deploy nothing. Re-run a cancelled run or a failed dispatch; otherwise fix it in a new PR, or revert |

### Step 2.4: Create GitHub Release

```bash
# A draft left by a failed run, or made by an org workflow, is published, never duplicated
gh release list --json tagName,isDraft -q '.[] | select(.isDraft) | .tagName'
gh release edit vX.Y.Z --draft=false --title "vX.Y.Z - <name>" --notes-file notes.md  # the draft exists; replaces its generated title and notes
gh release create vX.Y.Z --title "vX.Y.Z - <name>" --notes-file notes.md  # it does not; the title is vX.Y.Z when unnamed
```

You write `notes.md` before this step. The notes say what upgraders must do, any security line (what is enforced, never what is deferred), and link the CHANGELOG entry at the tag (`blob/vX.Y.Z/CHANGELOG.md#...`: a relative link breaks on the release page) and the compare view; see the GitHub Artifact Register that `/pb-claude-global` writes into `~/.claude/CLAUDE.md`. Check the drafted notes and the CHANGELOG entry against it before this step, and read each claim in the notes as Step 2.1 reads the CHANGELOG, against `git diff <previous-tag>..vX.Y.Z`, measuring what is new from what is live where a deploy ran past the previous tag: a review earlier in the release does not cover them.

---

## Phase 3: Deploy & Verify

### Step 3.1: Execute Deployment

Run `/pb-deployment` for the full deployment workflow:

```bash
# Or if using make target
make deploy ENV=production

# Or trigger CI/CD deployment
# (push tag may auto-trigger in some setups)
```

A deploy the tag triggers is done only when its run shows `completed` and the job that deploys shows `success`: a run can conclude `success` with that job `skipped`, and a watcher's exit is not the result. `gh run list --branch vX.Y.Z` lists the tag's runs; `gh run view <id> --json status,jobs -q '.status, (.jobs[] | .name + ": " + .conclusion)'` reads one.

**Follow `/pb-deployment` phases:**
1. Discovery (identify deployment method)
2. Pre-flight (verify readiness)
3. Execute (run deployment)
4. Verify (health checks, smoke tests)
5. Finalize or rollback

### Step 3.2: Post-Deployment Verification

```bash
# Health check
curl -s [PROD_URL]/health | jq

# Smoke test critical flows
# [Project-specific verification]

# Check error metrics
# [Monitoring dashboard]

# Review logs
# [Log aggregator]
```

**Verification checklist:**
- [ ] Health endpoint returns OK
- [ ] Critical user flows work
- [ ] No new errors in logs
- [ ] Metrics look normal
- [ ] Alerts are quiet

### Step 3.3: Monitor Period

**Watch for as long as `/pb-preflight` 6.2 says, against the rollback trigger stated there. A service:**
- Watch error rates
- Monitor latency
- Check resource usage
- Be ready to rollback

### Step 3.4: Release Summary

```markdown
## Release Summary

**Version:** vX.Y.Z
**Released:** YYYY-MM-DD HH:MM
**Tag:** [link to tag]
**Release:** [link to GitHub release]

### What Shipped
- [Feature/fix 1]
- [Feature/fix 2]

### Verification
- Health check: PASS
- Smoke tests: PASS
- Monitoring: NOMINAL

### Post-Release
- [ ] Close related issues
- [ ] Update project board
- [ ] Announce (if applicable)
```

### Step 3.5: Release Retention

Once the watch ends without a rollback, offer to delete the releases past the newest N. N is 10 unless a line in the project's `CONTRIBUTING.md` (at the root, in `.github/` or in `docs/`) starting `Release retention:` sets another number, or `all`, which skips this step. The offer quotes that line, or says there is none, and names the count and each release it would delete.

```bash
grep -s -H -m1 '^Release retention:' CONTRIBUTING.md .github/CONTRIBUTING.md docs/CONTRIBUTING.md

# Published releases past the newest N (here 10), oldest last; pre-releases count, drafts do not.
# --limit: the default of 30 cuts a long history short
gh release list --exclude-drafts --limit 1000 --json tagName,isLatest,publishedAt -q 'sort_by(.publishedAt) | reverse | .[10:][] | [.tagName, .isLatest] | @tsv'

# For each one: its asset count and notes, then the delete
gh release view <tag> --json assets,body -q '"assets: \(.assets | length)", .body'
gh release delete <tag> --yes  # never --cleanup-tag
```

Ask for each delete on its own, never in the same step as the release. Skip a release marked Latest. Stop on one with assets: its download links go with it, and installers that fetch them break. The tag stays, so tag links and rollback by tag keep working. The notes do not: copy anything in them the CHANGELOG lacks first. Skip one whose notes carry a security line that users of an older line still need. If N is below 1, or more than one release falls past N, stop before any delete and show the list and where N came from.

---

## Hotfix Release (Streamlined)

For an urgent fix that gets its own tag. The tag holds what production runs plus the fix.

```bash
# 1. Merge the fix, with any package version bump, into main: /pb-ship's Escape Hatch, up to and including its merge

# 2. Read what main would ship. <live> is the commit production runs, by the deploy's own record (no service: the newest release tag, which git describe on main can miss)
git fetch origin --tags
git switch main && git pull origin main
git diff <live> HEAD

# 3. Only if that shows more than the fix, and the user picks the fix alone
git switch -c hotfix/vX.Y.Z <live>
git cherry-pick <fix>   # its commit on main; a merge commit takes -m 1
git diff <live> HEAD    # only the fix now
make lint && make typecheck && make test
git push -u origin HEAD

# 4. Step 2.3's CI check on this commit (the CI check only: that block opens by switching to main), then the tag
git tag -a vX.Y.Z -m "vX.Y.Z"
git push origin vX.Y.Z

# 5. Deploy this checkout, unless the tag already does
make deploy ENV=production

# 6. Verify
curl -s [PROD_URL]/health | jq

# 7. Document, on main: a [vX.Y.Z] section in CHANGELOG.md, below [Unreleased]
#    (>> would land after the version link footer)
```

After step 2, show the user what the diff holds and ask which to ship before any tag. If the deploy does not say what is live, ask that first.

| The diff shows | Offer |
|---|---|
| Only the fix, or nothing | Tag main: skip step 3 |
| More than the fix | The fix alone, by step 3 (recommended), or all of main as a regular release, from Phase 1 |
| Something live removed, because main never got it | Step 3, which keeps it, then a PR that brings it to main, if main needs it, before the next release |

If the cherry-pick conflicts, or main no longer has the bug, make the fix on the hotfix branch and get that diff reviewed and approved before the tag. The next release runs `/pb-ship`'s Full Suite.

---

## Rollback

If release verification fails:

```bash
# Immediate rollback via /pb-deployment
kubectl rollout undo deployment/[app-name]
# or
make rollback

# Verify rollback
curl -s [PROD_URL]/health | jq

# Notify team
echo "⚠️ Release vX.Y.Z rolled back - investigating"

# Document
# Add to incident log or CHANGELOG
```

**After rollback:**
1. Run `/pb-incident` if user impact
2. Investigate root cause
3. Fix issue
4. Re-run release process

---

## Release Checklist Summary

```
PHASE 1: READINESS GATE
[ ] Quality gates pass (lint, typecheck, test)
[ ] CI green
[ ] Code quality verified
[ ] Security reviewed
[ ] Tests adequate
[ ] Docs accurate
[ ] Senior sign-off: GO

PHASE 2: VERSION & TAG
[ ] CHANGELOG updated with version entry
[ ] Version bumped in package files
[ ] CI check read on the commit to tag (Step 2.3)
[ ] Deploy workflow dispatched on main, run headSha = HEAD
[ ] Git tag created (vX.Y.Z)
[ ] GitHub release created

PHASE 3: DEPLOY & VERIFY
[ ] Deployment executed (/pb-deployment)
[ ] Health check passing
[ ] Smoke tests passing
[ ] Metrics normal
[ ] Monitor period complete
[ ] Release summary documented
[ ] Releases past the newest N offered for deletion, one at a time
```

---

## Related Commands

- `/pb-deployment` - Execute deployment to target environments
- `/pb-ship` - Full review workflow before release
- `/pb-pr` - Create pull requests for release branches
- `/pb-review-hygiene` - Comprehensive project health review

---

*Release with confidence. Verify thoroughly. Rollback without hesitation.*
