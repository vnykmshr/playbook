---
name: "pb-pause"
title: "Pause Development Work"
category: "development"
difficulty: "advanced"
model_hint: "sonnet"
execution_pattern: "sequential"
related_commands: ['pb-resume', 'pb-start', 'pb-standup', 'pb-handoff', 'pb-desk']
last_reviewed: "2026-12-23"
version: "1.12.0"
version_notes: "v1.12.0: Step 3a carries an old entry's unsurfaced Session Recap into the new entry before archiving, so a second pause without a resume between does not bury it. Step 0 offers /pb-desk once when hand-written private files have no backup, saying what a desk needs; a no is recorded in todos/.desk-declined and not asked again. A project with a desk runs the desk's pause steps last. The health check sends an over-budget auto-loaded file to /pb-context-review Step 4 (Consolidate Auto-loaded Layers) and working context to its Step 3 (Archive Stale Session Data)."
breaking_changes: []
---
# Pause Development Work

Gracefully pause work. Use before stepping away for hours, days, or longer.

**Mindset:** Future you will resume this. Leave breadcrumbs that make recovery effortless. Apply `/pb-preamble` thinking: be honest about blockers. Apply `/pb-design-rules` thinking: document decisions and trade-offs.

**Resource Hint:** sonnet - state preservation, context hygiene, handoff documentation

---

## Modes

```
/pb-pause              → Standard (default): commit, push, pause note, health check
/pb-pause deep         → Deep: standard + refresh working context + update CLAUDE.md
```

**When to use deep:** After releases, heavy sessions with structural changes, or before extended breaks. Standard mode's health check will flag stale context layers. That's your signal.

---

## Short Breaks (No Command Needed)

For breaks of a few hours:

```bash
git status                          # verify what's modified
git add <specific files>            # stage your in-flight work; never git add -A
git commit -m "wip: [current state]"
git push
```

That's it. No pause notes, no health check. Use `/pb-pause` when you need to preserve context for future-you or someone else.

---

## Standard Mode (Default)

### Step 0: Bootstrap the `todos/` Tree

The rest of this command writes into `todos/`. On a project's **first** pause none of it exists yet, so create what is missing before writing:

```bash
mkdir -p todos/done
# todos/pause-notes.md is created by Step 3; the working context by /pb-context (deep Step 5).
```

Confirm `todos/` is gitignored; if it is not, add it. Each note has one home, by lifetime and audience. `todos/` holds session state (position, scratch, reflection) and is never tracked. Durable and public belongs in `docs/`. Durable and private belongs in a private repo, because git does not keep `todos/`.

**Offer a desk once.** If the project keeps hand-written private files that would cost work to rebuild (a recap archive, a local instruction file, a notes or memory dir), no desk or other backup holds them, and `todos/.desk-declined` does not exist, offer `/pb-desk` and say what it needs: a private GitHub repo, `gh`, `gitleaks`, `jq` and `rsync`. On a no, write today's date to `todos/.desk-declined` and do not offer again while it exists. A project with a desk runs the desk's pause steps (`/pb-desk`) last, once this pause has written its files.

Do not treat a missing file as "nothing to preserve." A first pause is exactly when the breadcrumbs matter most.

---

### Step 1: Preserve Work State

```bash
git status
git stash list

# Option A: Commit (preferred)
git status                              # verify what's modified
git add <specific files in your scope>  # never git add -A
git commit -m "wip: [describe current state]"

# Option B: Stash if not ready to commit
git stash push -m "WIP: [describe what's stashed]"
```

**Rule:** Never leave uncommitted work on a local-only branch overnight.

**The commit is automatic; the push is not.** Preserving work state is what you invoked this command for, so committing needs no further permission. Publishing is a separate decision with a different blast radius, and pause runs at the moment you are least able to catch a bad one: end of session, on whatever branch you happen to be on, which is sometimes `main`.

State the branch and what would be pushed, then wait for an explicit go in a new message:

```bash
git log --oneline @{u}..HEAD 2>/dev/null || git log --oneline -5   # what would publish
git push origin $(git branch --show-current)                       # only after a go
```

If the go does not come, say the work is committed locally and unpushed. That is a complete pause, not a failed one.

---

### Step 2: Update Tracking (If Applicable)

If the project has trackers (`todos/*.md`, GitHub Issues, project boards):

- Mark completed tasks as done
- Update status of in-progress items
- Document blockers with specifics
- Note scope changes or newly discovered tasks

Check each item against the code before marking it done or trimming it. A summary line ("steps 1-5 done") drifts from the items under it.

Skip this step if there are no active trackers.

---

### Step 3: Write Pause Notes + Context Hygiene

**3a. Archive old entries:** before overwriting, move any existing entries in pause-notes to `todos/done/pause-notes-archive-YYYY-MM-DD.md`; if that name is taken, suffix the time (`-HHMM`). Never overwrite an archive. An old entry's `### Session Recap` that still holds findings, not `/pb-resume`'s one-line pointer, was never surfaced: carry it into the new entry's recap under its date, since `/pb-resume` Step 0 reads only the latest entry.

**3b. Write pause entry:** replace contents of `todos/pause-notes.md`:

```markdown
# Pause Notes

Latest session pause context. Old entries archived to `todos/done/`.

---

## Pause: [Date] ([context])

**Branch:** [name] | **Commit:** [hash] | **Status:** Clean/WIP

### Where I Left Off
- Working on: [what]
- Progress: [status]
- Blocked on: [if anything]

### What Shipped (if applicable)
- [version]: [what shipped]

### Next Session
1. [Immediate next action]
2. [Following action]

### Open Questions (if any)
- [Question] - [context]

### Session Recap
*(Assistant-written -- thorough reflection on the session)*

Key observations:
- [observation]

Patterns / playbook feedback:
- [pattern or playbook command that needs attention]
```

Target: ~30-40 lines. Be specific about what's next. Skip sections that don't apply. The Session Recap section is written by the assistant, not the user: it is a thorough analysis, not a quick skim.

**3c. Rescue scratch links:** the session scratch directory your tool gives you need not outlive the session, and a link into it breaks with it. Grep the notes that outlive the session (pause notes, cursors, briefs) for that path; copy each file it points at into `todos/` and repoint the link.

**3d. Context health check:**

```bash
wc -l ~/.claude/CLAUDE.md            # Global (target: <200)
wc -l .claude/CLAUDE.md              # Project (target: <200)
# memory/MEMORY.md                   # Auto-loaded (target: ~100)
wc -l todos/*working-context*.md    # Working context, any project filename (target: ~50)
wc -l todos/pause-notes.md           # Pause notes (target: ~30)
```

Flag if:
- Working context version doesn't match `git describe --tags` → stale, consider `/pb-pause deep`
- Pause notes has multiple entries → archive old ones
- Any layer significantly over its soft budget → `/pb-context-review` Step 4 (Consolidate Auto-loaded Layers) for an auto-loaded file, Step 3 (Archive Stale Session Data) for working context

---

### Step 4: Write Session Recap

After the pause entry is written, reflect on the session and fill in the `### Session Recap` section of the pause notes. This is assistant-driven. The user does not fill it in.

**What to include:** Key observations (what was learned, what went wrong, what surprised you, what you'd do differently) and patterns/playbook feedback (did a playbook command mislead or help? is a command missing or wrong? did a workflow deviate and need correction?). Observations can target playbook commands, project workflows, or personal patterns.

**Depth:** Thorough reflection. Analyze the session's git log, conversation, decisions made, and paths not taken. If nothing meaningful happened, the section can be brief or omitted.

**Leave the recap in the pause notes. `/pb-resume` Step 0 owns the archive write, not this command.** Step 0 surfaces the recap, classifies each finding, then archives it. Archiving it here skips all three: Step 0a's dedup check finds the entry already in the archive and correctly moves on, so the findings are never surfaced and never classified. Pre-archiving defeats the surfacing the archive exists to feed.

Where it lands is `/pb-resume`'s decision: the project's recap archive, wherever this project's recaps already go. A project that has none starts one at `todos/done/lessons.md`, the default because `todos/` is gitignored and already holds the pause notes these continue. An existing archive stays where it is and keeps receiving entries: a second location forks the record whether or not a pointer connects them.

---

## Deep Mode

Run standard mode first, then continue with these steps.

### Step 5: Refresh Working Context

Run `/pb-context` to update the working context document:

```bash
# Verify currency
git describe --tags
git log --oneline -5
```

Update in working context:
- Current version (if changed)
- Recent commits section
- Active development section
- Session checklist commands still work

---

### Step 6: Update Project CLAUDE.md

Run `/pb-claude-project` if the session introduced:

- New patterns or conventions
- Architecture or structural changes
- Tech stack additions
- New commands or scripts
- Workflow changes

**When to skip:** Minor bug fixes, small features, no structural changes.

Follow `/pb-claude-project` Step 0 and Output Location.

---

### Step 7: Run any handoff the session wrote

Skip when the session produced no document another repo or person will follow. Otherwise `cd` to where the receiver will be standing and execute its opening moves (see `/pb-handoff` Step 6).

A handoff pauses cleanly and reads correctly from inside the repo that wrote it, because that repo supplies every working directory, installed package and credential its instructions assume. Writing it is not verifying it, and the gap surfaces on the receiver's first five minutes rather than on yours.

---

## Cleanup (Optional, Extended Breaks)

For vacations, handoffs, or long breaks:

```bash
# Delete merged branches
git branch --merged main | grep -v main | xargs git branch -d

# Review and drop old stashes
git stash list
git stash drop stash@{n}
```

Additional checks:
- All work committed and pushed
- CI passing on current branch
- PR status clear (draft/ready/blocked)
- Team notified if applicable

---

## Related Commands

- `/pb-resume` - Get back into context after a break
- `/pb-start` - Begin work on a new feature or fix
- `/pb-standup` - Post async status update to team
- `/pb-handoff` - Write a handoff for another repo or person (deep Step 7 runs it)
- `/pb-desk` - A private repo for durable private files the project's repo does not keep

---

*Future you will thank present you. Leave context, not mysteries.*
