---
name: "pb-release"
title: "Release to Production"
category: "deployment"
difficulty: "advanced"
model_hint: "sonnet"
execution_pattern: "sequential"
related_commands: ['pb-deployment', 'pb-ship', 'pb-pr', 'pb-review-hygiene']
last_reviewed: "2026-12-22"
version: "1.6.0"
version_notes: "v1.6.0: Step 3.3 watches for as long as /pb-preflight 6.2 says, no longer a fixed 15 minutes. Step 1.3 checks that a Go module path's `/vN` matches the tag's major. Step 2.1 checks each CHANGELOG entry, and Step 2.4 each claim in the notes, against the diff from the last tag; Step 2.4 publishes an existing draft with the release's own title and notes and links the CHANGELOG at the tag. Step 3.1 counts a tag-triggered deploy done only when its run is completed and the deploy job succeeded, not skipped."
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
├─ Code quality verified         ├─ Version bumped              ├─ /pb-deployment
│  (via /pb-review-hygiene)      │                              │  (execute deployment)
│                                ├─ CHANGELOG updated           │
├─ CI passing                    │                              ├─ Health check
│                                ├─ Git tag created             │
├─ Security reviewed             │                              ├─ Smoke tests
│  (via /pb-security)            ├─ GitHub release created      │
│                                │                              ├─ Monitor metrics
├─ Tests adequate                │                              │
│  (via /pb-review-tests)        │                              └─ Release summary
│                                │
├─ Docs accurate                 │
│  (via /pb-review-docs)         │
│                                │
└─ Senior sign-off               │
   (final gate)                  │
```

Run from `/pb-ship`: the reviews ship ran satisfy the matching Phase 1 gates; run the rest.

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

```bash
# Check CI status on main/release branch
gh run list --limit 3
gh run view [RUN_ID]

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
- [ ] Code quality reviewed
- [ ] Security reviewed
- [ ] Tests adequate
- [ ] Docs accurate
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

If a deploy workflow can be dispatched by hand, the block runs it on main after the pull and checks the run before tagging: the tag then publishes a build already seen working. `--ref` takes a branch, not a SHA, so the check filters by `--commit`: wait until it prints `success`. It prints an empty line while the run is queued or running, and keeps doing so if main moved past your pull: pull again.

```bash
# Ensure on main branch with latest
git checkout main
git pull origin main

# Verify clean state
git status  # Should be clean

# Deploy dispatch, if the workflow takes one (deploy.yml stands for its file name)
gh workflow run deploy.yml --ref main
gh run list --workflow deploy.yml --event workflow_dispatch --commit "$(git rev-parse HEAD)" --json conclusion -q '.[0].conclusion'

# CI check: tag only after CI is green on this exact commit (full SHA: a short one lists nothing)
gh run list --commit "$(git rev-parse HEAD)" --json workflowName,createdAt,conclusion -q 'group_by(.workflowName) | map(max_by(.createdAt)) | .[].conclusion'

# Create annotated tag
git tag -a vX.Y.Z -m "vX.Y.Z - <name>"   # the release title, or vX.Y.Z when unnamed

# Push tag
git push origin vX.Y.Z
```

The CI check reads each workflow's newest run for this commit, so a cancelled run that a re-run replaced does not block. It passes when it prints at least one line and every line is `success`. An empty line is a run still going and no output is a run not registered yet: wait. Skip it only when no workflow runs on a push to this branch.

### Step 2.4: Create GitHub Release

```bash
# A draft left by a failed run, or made by an org workflow, is published, never duplicated
gh release list --json tagName,isDraft -q '.[] | select(.isDraft) | .tagName'
gh release edit vX.Y.Z --draft=false --title "vX.Y.Z - <name>" --notes-file notes.md  # the draft exists; replaces its generated title and notes
gh release create vX.Y.Z --title "vX.Y.Z - <name>" --notes-file notes.md  # it does not; the title is vX.Y.Z when unnamed
```

You write `notes.md` before this step. The notes say what upgraders must do, any security line, and link the CHANGELOG entry at the tag (`blob/vX.Y.Z/CHANGELOG.md#...`: a relative link breaks on the release page) and the compare view; see the GitHub Artifact Register that `/pb-claude-global` writes into `~/.claude/CLAUDE.md`. Check the drafted notes and the CHANGELOG entry against it before this step, and read each claim in the notes as Step 2.1 reads the CHANGELOG, against `git diff <previous-tag>..vX.Y.Z`, measuring what is new from what is live where a deploy ran past the previous tag: a review earlier in the release does not cover them.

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

For urgent fixes that don't warrant full ceremony:

```bash
# 1. Quick quality check
make lint && make test

# 2. CI green on this commit: Step 2.3's CI check

# 3. Fast version bump
git tag -a vX.Y.Z -m "vX.Y.Z"
git push origin vX.Y.Z

# 4. Deploy immediately
make deploy ENV=production

# 5. Verify
curl -s [PROD_URL]/health | jq

# 6. Document: a [vX.Y.Z] section in CHANGELOG.md, below [Unreleased]
#    (>> would land after the version link footer)
```

**Hotfix rules:**
- Still requires passing tests
- Still requires CI green
- Streamlined review (skip full /pb-review-* suite)
- Must document in CHANGELOG after the fact
- Schedule full review for next regular release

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
