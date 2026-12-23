---
name: "pb-forge"
title: "Lifecycle Step-Runner"
category: "development"
difficulty: "advanced"
model_hint: "opus"
execution_pattern: "interactive"
related_commands: ['pb-what-next', 'pb-review', 'pb-huddle', 'pb-preflight', 'pb-ship']
last_reviewed: "2026-12-23"
version: "1.11.0"
version_notes: "v1.11.0: The vet saves each TAKE's tested replacement text as a diff under todos/ with its rulings. For a release, every finder reads the range from the last tag; before the cut is committed, the cut and notes are read as /pb-release Steps 2.1 and 2.4 say and the PR title against the same range, which with handcraft and the register check is the gate for a release-docs commit; Land names /pb-release. A diff that changes how a network service takes input gets a /pb-tavis-security pass, run for a release and offered otherwise. A re-review round's vet lands under the user's confirmation at the first vet stop unless the user held re-review back, and stops again only at the cap, on a re-review range whose diff is empty, on a tree change no TAKE explains, on a design question or an instrument change, or on a vet ruling that reverses or narrows a ruling the user made. An arc that starts at Execute (--arc build) still stops at Execute→Self-gate. The rule for pulling a versioned change out of a release now lives in docs/command-versioning.md. Closing the cursor repoints each file a later session reads to find open work, ignored files included; archives keep their paths. Evidence a record cites from a worktree or scratch directory is copied under todos/. A TAKE that claims something about every output of a command or search, or says what a script or tool does or gives steps that run one, is checked against every output or every path the claim crosses; running the text's own steps is a sample. When the deliverable names published surfaces, Land checks whether each carries the change and states how it gets it. The vet removes its scratch worktree once the diff is saved in the main checkout's todos/. Code-review runs from a fresh agent that wrote none of the change, briefed with the commit ranges only, and so does each re-review round, on the fixes. Fix commits the TAKEs, each commit passing the project's tests, and no longer offers the --no-auto-commit hold; a TAKE with nothing to commit is read at signoff. The after-Land list names notes left in other projects' inboxes."
breaking_changes: []
---
# Lifecycle Step-Runner

`/pb-forge` drives one deliverable to its next stage and runs it: the executing twin of `/pb-what-next`. Where what-next tells you which command to run, forge runs it, remembers where you are in the arc, and stops where you need to decide.

**Resource Hint:** opus - judgment at the seams (genuine fork? execute done? finding real?) plus orchestration of architect-tier sub-skills.

**Tool-agnostic:** Claude Code users invoke as `/pb-forge`. Using another tool? Read this file and drive the stages yourself; the arc cursor is a plain markdown file you can keep by hand.

---

## Mindset

Apply `/pb-preamble` thinking (challenge each stage; skip what doesn't earn its place) and `/pb-design-rules` thinking (simple by default, fail noisily at the seams, distrust "one true way"). Forge drives; it does not think for you. Every point where you'd exercise judgment is a stop, not an auto-advance.

---

## When to Use

- A deliverable (idea, PRD, issue, feature) that crosses several stages and you don't want to hold the sequence in your head.
- The outer arc (think -> ... -> release), which you run rarely enough that it never becomes muscle memory, unlike the daily start/review/commit inner loop.
- Resuming a deliverable mid-arc: forge knows the stage so you don't have to reconstruct it.

Skip it for one-liners and single-stage work: invoke that one stage directly.

---

## The Arc

Forge walks these stages. It auto-runs the mechanical ones, hands off during execute, and stops hard wherever judgment or an external action is involved.

| Stage | Forge runs | Stops at |
|-------|-----------|----------|
| Frame | `/pb-think` on the deliverable | confirm direction |
| Pressure-test | `/pb-huddle`, only when a genuine fork exists; else skips | resolve forks |
| Plan | `/pb-plan` (sketch + spec) | confirm vetted picks |
| Execute | hands off to `/pb-start` or `/pb-todo-implement`; releases control | inner loop owns it |
| Self-gate | Find, vet and fix, judge (see "Self-Gate Chain" below) | vet rulings, signoff |
| Peer | `/pb-pr` opens the PR, its body checked against the register first. No remote: skipped, and Land is the local merge | external: approve |
| Land | merge, then sync, then release (`/pb-release` through its post-deploy watch; Self-gate satisfies the Phase 1 gates it ran, and CI and Step 1.3's checklist still run); tag message and notes checked against the register before each stop | external: each separate |

The arc is the default for new, non-trivial work. Triage decides how much of the front you actually run.

**Every stop carries vetted leans.** Where you rule (direction, forks, plan picks, vet rulings, a release call), forge brings its lean on each item: TAKE, AMEND or REJECT, with the reason. Before the stop, the lead for that lane vets the leans, convening lenses as in `/pb-huddle` only for items it cannot settle alone. The vet reads what each lean rests on (the plan, the diff, the cut, the measurement, prior rulings on the same item), not only the lean, because that is where gaps surface; a script that derives its check from the same rule as the work cannot be the vet. A gap the vet finds goes back into the work before the stop, and the stop names what changed and any dissent the lead could not close. You confirm or override. An aside you make while the vet runs is input to the vet, not a ruling: the stop comes after the lead reports.

---

## Self-Gate Chain

Self-gate runs in three phases: find, then vet and fix, then judge. Every gate that edits runs before the last gate that judges. Sub-stages are named, and the cursor records them by name.

**Find.** Inside forge, every finder runs report-only: it reports what it would fix and edits nothing. `/pb-review` has `--report-only`; handcraft and preflight have no such mode, so forge tells them to report instead of fixing. When the cursor records that Land includes a release, every finder reads the release range, last tag to HEAD, not the arc's diff alone.

| Sub-stage | What it catches | Trigger |
|-----------|----------------|---------|
| self-review (`/pb-review --report-only`) | Lint, tests, conventions | Always |
| code-review (`/code-review` at high effort) | Bugs and correctness: an independent pass | `>3 files` or `>50 LOC` or new command or security/auth/regex in diff, or docs that record rulings, decisions or quotations (a misplaced quote is a correctness bug that prose gates read past). Runs when the cursor records that Land includes a release; otherwise, or when that is not yet recorded, forge offers it and runs it on the user's yes. It forks its caller, so it is invoked by a fresh agent that wrote none of the change, never by the session that did or a fork of that session, and that agent returns the findings once the review finishes. The agent's brief is the commit ranges, with no summary, intent or findings already raised. `/code-review` cannot make worktrees, and a branch name reviews only commits ahead of its base |
| handcraft (`/pb-handcraft`) | Prose quality, voice, clarity | Content/docs changes (markdown commands, prose in any file) |
| security (`/pb-tavis-security`) | Abuse a bug hunt reads past: a limit bypassed through another input, output or memory many times the input, an origin taken from the request | The diff changes how a network service takes input (handlers, parsing, size limits, auth, CORS). Runs when the cursor records that Land includes a release; otherwise, or when that is not yet recorded, forge offers it and runs it on the user's yes |
| preflight (`/pb-preflight`) | Ship-readiness wiring: gaps, not issues | Always: its Step 0 scopes the gate to your surface, which is what makes Always honest on a non-service project |

**Vet and fix.** When the finders report at least one finding:

1. **Vet.** The lead from the findings' lane rules on each one: TAKE with the fix, REJECT with why, or DEFER with where it goes. The lead convenes two or three more lenses, as in `/pb-huddle`, only for findings it cannot settle alone (disputed, cross-lane, or reversing a prior ruling) and briefs them with those findings and the hard constraints only. A TAKE that changes a sample, a flag or a claim carries its replacement text, which the vet has run or tested in a scratch copy (a `git worktree`, never `git stash`: every worktree shares one stash list) and saves as a diff under the main checkout's `todos/` with its rulings (`git add -N` a new file first, or the diff leaves it out), then, once that file is there, removes that worktree (`git worktree remove --force <path>`); the fix applies that text verbatim, and a TAKE the vet cannot run is a DEFER. A TAKE whose text claims something about every output of a command or search, or says what a script or tool does or gives steps that run one, is checked against every output or every path the claim crosses, not a sample; running the text's own steps is a sample. Forge stops once with the rulings; the user confirms or overrides them. Replacement text the vet did not test, whether an override at the stop or a later change and even on the user's instruction, goes back to the vet before it lands.
2. **Fix.** Record the round's pre-fix SHA once, beside the rulings: HEAD, on a clean tree (`git status --porcelain` prints nothing). Commit the TAKEs and nothing else, each commit passing the project's tests on their exit code before the next; a tree change no TAKE explains stops the round. Fix is done, resumed or not, when every TAKE with something to commit is in, the tree is clean and the tests pass on HEAD. A fix that approximates a spec runs against the cases the spec names before re-review.
3. **Re-review.** An independent pass, from a fresh agent as in the code-review row, on the range from the round's pre-fix SHA to HEAD, both given as SHAs: the fixes are a new surface. A TAKE with nothing to commit (an ignored file, a PR body) is outside the range, and signoff reads it where it landed. A range whose diff is empty stops the round; it is not a pass: forge says why the range lacks each TAKE, and the user sends the round back to Fix or on to Judge. Findings go back to the vet. When they are counterexamples to a fix that approximates a spec (a regex standing in for a parser), propose the instrument change at round 1, not at the cap. A finding on what a sentence says, where a fix already reworded that sentence for an earlier finding, is a design question, not a TAKE, unless a check settles it (a wrong flag, path or quotation stays a TAKE). The stop puts the question to the user at that round, not at the cap; a new wording the user picks goes to the vet as a TAKE.

Stop when a vet takes nothing. At most two re-review rounds: if a third is needed, forge stops and proposes a guard or test for that defect class, and the user decides, as `/pb-review`'s loop detection escalates. A re-review round's vet lands its rulings under the user's confirmation at the first vet stop, which covers the re-review rounds unless the user held them back. In the re-review rounds, forge stops again only at the cap, on an empty diff, on a tree change no TAKE explains, on a design question or an instrument change (above), or on a vet ruling that reverses or narrows a ruling the user made; that last stop carries a lean, and findings that do not depend on it go on.

**Judge.** Preflight first runs again, report-only, on the final tree; a new gap goes to the vet and reopens signoff.

| Sub-stage | What it checks | Trigger |
|-----------|----------------|---------|
| signoff | The vet's lead reads the diff against the vet record: every TAKE landed and nothing outside the rulings changed. Go, or reopen a named finding | A fix landed. If the vet took nothing, its record is the signoff |

**Triggers are concrete OR gates, not judgment calls.** "My diff is 3 files and 40 lines" → no code-review. "I added a new command" → code-review. No "should I?" hand-wringing.

**Belt-and-suspenders exit.** If the user stops at any sub-stage ("fix the code-review findings first"), forge records it as done in the cursor and the next as pending, by name. Re-invoking forge resumes at the pending sub-stage, not the start of Self-gate.

**Tail mode.** `--arc tail` on already-completed work skips sub-stages recorded as done in the cursor. A cursor with no sub-stage records, or a pre-1.5.0 cursor (numbered sub-stages), runs the full chain; the user can skip explicitly.

---

## Triage: How Much Arc to Run

Forge reuses the scope signal `/pb-start` already establishes (size: small/medium/large; mode: expand/hold/reduce) to decide how much arc to run, with no new triage taxonomy.

- **Small and obvious** -> skip the front (think/huddle/plan), hand straight to the inner loop.
- **Medium or large, or a genuine fork in the approach** -> run the full arc.
- **Override:** `--arc full | build | tail` when you already know.
  - `full`: every stage. `build`: skip the front, start at execute. `tail`: review -> land only, for work already done.

If triage keeps short-circuiting to the tail on your real work, that's the signal the front arc isn't earning its place here.

---

## The Slice Escape

The front arc (Frame, Pressure-test, Plan) produces text about work. Nothing in it can fail, so it can iterate indefinitely and feel productive the entire time. Forge counts the iterations and forces the question.

**The counter.** The arc cursor keeps a front-arc tally: increment it each time forge re-enters Frame, Pressure-test, or Plan for the same deliverable without having reached Execute in between. Revisions inside one stage count. A re-run the user asked for counts.

| Tally | Forge |
|-------|-------|
| 1 | proceeds normally |
| 2 | states the count, asks what this round will find that the last did not, and offers the slice |
| 3 | **stops.** Proposes the smallest slice that executes; does not re-enter the front arc until it is built or explicitly declined |

A front-arc gate that returns a verdict of *not ready* moves the tally regardless of which stage produced it. Two rounds is the point to reach for an executable, not five.

**The slice** is the smallest thing that runs against real inputs: real data, real files, the real adjacent system. Not a mock, not a skeleton returning constants. Its job is to produce artifacts a review cannot: something that fails, or passes when it should not. Prefer the path that is also the production path; a slice built on a shortcut proves the shortcut.

**Every acceptance gate states its falsifier before it is run the first time.** "Done when X," where X is observable and could come out either way. A gate phrased as an open question (*could a reader who has never seen this implement it?*) has no failing condition and therefore no passing one. It returns NO for as many rounds as it is run, and each NO reads as a finding rather than as evidence the instrument is broken. If you cannot state what would end the gate, the gate is not ready to run.

**The tell is usually in your own writing.** "Another round will likely find another layer" is not a plan; it is a prediction that the loop does not converge. Read it as the stop signal it is.

---

## Execute Hand-off

Execute is where forge gets out of the way. It invokes `/pb-start` (or `/pb-todo-implement` when a plan exists), records the branch and plan path in the arc cursor, and releases control. From there the inner loop and `/pb-pause` / `/pb-resume` own session continuity exactly as they do today; forge does not wrap or micromanage your coding.

A plan whose steps carry falsifiers is Execute's scope: the execute command takes it as given. Forge treats execute as complete when you say so. Hints it offers but never acts on alone: the plan's tasks are all checked, or the tree is clean and ahead of main. When execute is done, put anything the commits do not show (deviations, open findings) in the cursor, compact the context or start fresh, then re-invoke `/pb-forge` to pick the arc back up at the next stage.

---

## The Arc Cursor

Forge keeps one file per deliverable at `todos/forge/{slug}.md`, under the dev-only `todos/` tree, gitignored, not a tracked artifact. It holds:

- current stage, ending at `SHIPPED`
- front-arc tally (see "The Slice Escape"), reset to 0 on reaching Execute
- whether Land includes a release, recorded when forge first writes the cursor, at whatever stage the arc starts (it decides whether code-review runs or is offered)
- Self-gate progress by sub-stage name, and each vet round's rulings and pre-fix SHA
- deliverable paths as they appear: sketch -> plan -> branch -> PR
- the falsifier stated for any acceptance gate the front arc runs
- decisions resolved at each seam, written as they are made
- the next action, and the path of everything the next leg needs (briefs, panel records, measurements; a reviewer's record is its findings, not its transcript), under `todos/`, never only in the conversation or a session scratchpad; evidence a record cites from a worktree or scratch directory is copied under `todos/` too
- the after-Land list: every step the plan defers to Land or the cursor's close (tracking-file rows, link and status updates, archive moves, notes left in other projects' inboxes, each note updated to what shipped), so none rests on memory
- one log line per stage transition

This file is the `/pb-resume` hook for the arc. Where `/pb-resume` tells you the session state (branch, uncommitted work), the cursor tells you the arc state (which stage, what's next): one command to resume a deliverable you left days ago, no reconstruction.

**Leg boundaries.** Plan→Execute and Execute→Self-gate end a leg: the next stage needs nothing from the conversation that the cursor does not hold. At each, the cursor is written, one line is said, and work stops: "Leg done, cursor current. Continuing now: compact the context, then re-invoke `/pb-forge <slug>`. Stopping: start fresh later and re-invoke it." Forge does this at Plan→Execute, and the Execute hand-off runs on the re-invoke; whoever ran Execute does it at Execute→Self-gate, an arc that starts at Execute (`--arc build`) included. At Peer, which can wait days on approval, forge says the stopping half. Never mid-stage.

**Closing the cursor.** After the last Land stop the deliverable needs (the release if it ships one, the merge if not), set the stage to `SHIPPED`, replacing the stage word and leaving the log lines, then move the file to `todos/done/forge-<slug>.md`, running `mkdir -p todos/done` first; if that name is taken, suffix the date and time (`-YYYYMMDD-HHMM`); never overwrite an archive. Before the move, search the project for the cursor's path, ignored files included, and repoint each hit a later session reads to find open work (a context file, a project CLAUDE.md); archived records keep the path they recorded, and a long-lived pointer names `todos/forge/`, never one cursor. Move, never delete: the archive is the record. A deferred release is still needed, so the cursor stays at Land. If the move fails, leave the `SHIPPED` cursor: `/pb-resume` lists it and offers the move. `SHIPPED` is the stage resume keys on, so do not mark a finished arc any other way. A repo that tracks its cursor gets the close commit after the tag.

---

## External Actions Stop Hard

Opening a PR, merging, syncing to remote, and releasing are stops under the global External Action Gate in `~/.claude/CLAUDE.md`, which also holds the GitHub Artifact Register. Forge states each and waits for the approval that gate requires, so you never tag a release on a reflex. Before Land, read what the previous Land left: its deploy runs, its release notes if it published any, and the traps its cursor logged; release docs (the CHANGELOG cut, the notes) follow the final code commit. Self-gate never saw them: before the cut is committed and the PR merged, read the cut, the notes and the PR title against `git diff <last-tag>..HEAD` as `/pb-release` Steps 2.1 and 2.4 read the CHANGELOG and notes; then run handcraft on the cut and check it against the register. These checks, not the Self-gate chain, are the gate for a commit that changes only release docs. When the deliverable names published surfaces (a site, a package registry), Land checks whether each carries the change and states how it gets it: a tag, a gated deploy, or nothing, with the reason.

---

## Resumption

Re-invoking `/pb-forge` on a deliverable with an existing cursor resumes at the recorded stage. Forge reads the cursor, confirms the stage with you, and continues. It does not re-run completed stages. A `SHIPPED` cursor has no next stage: forge offers to archive it.

---

## Related Commands

- `/pb-what-next` - The recommending twin; suggests the next command without running it.
- `/pb-review` - Self-review, the first finder in Self-gate.
- `/pb-huddle` - How Self-gate's vet panel runs (a lead plus lenses).
- `/pb-preflight` - Ship-readiness wiring, a Self-gate finder.
- `/pb-ship` - The ship workflow (PR -> merge -> release) forge's tail stages map to.

---

*Drive the arc. Stop where you decide. Resume where you left off.*
