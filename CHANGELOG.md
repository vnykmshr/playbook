# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

### Added

- **`scripts/install.sh --target agents`.** Installs every command as a skill in `~/.agents/skills`, which Codex and Pi read; `scripts/uninstall.sh` removes them.
- **Gate extension for Pi.** `hooks/pi-gate.js` asks before the commands the gate hook covers; Pi asks for nothing on its own. Copy it in by hand (`hooks/README.md`).
- **Shorter command list on Pi.** Pi shows the model 21 commands; the rest start with `/skill:pb-x`. Re-run `scripts/install.sh --target agents` if you installed it from main.
- **`/pb-release` v1.7.0.** Says what to run for a project with no service.

### Security

- **Gate hook.** `gh release delete` has its own label, and more `gh` and `wrangler` write and credential commands ask. A long command no longer times the hook out, which let it through.
- **Gate hook sample.** `hooks/README.md` sets `onFailure: "block"`, so a hook that times out or is missing blocks the command; add it to your `settings.json` entry (Claude Code v2.1.295 or later).
- **Codex and Pi skills.** They no longer send the model looking for a global instructions file, which on Pi led it to open `~/.claude/CLAUDE.md` and send it to the model's provider. If you installed from main, re-run `scripts/install.sh --target agents`.
- **`/pb-context-review` v2.4.4.** The violations audit is marked Claude Code only, because it sends past transcripts to the model's provider.

### Changed

- **`/pb-preflight` v1.7.0.** 4.3s also compares the live site before the deploy.
- **`/pb-desk` v1.1.0.** A script changed by a pending release is copied after that release's review.
- **`/pb-settle` v1.3.0.** A row that arrives between the vet and the stop is vetted first; a later one waits for the next round.
- **`/pb-huddle` v1.12.0.** Quotes are checked verbatim against their source.
- **`/pb-context-review` v2.4.4.** The memory index is no longer expected to hold a context diagram.
- **`/pb-review-incoming` v1.3.1.** Reverting an unpushed batch is no longer called free.
- **`/pb-threat-hunt` v1.2.2.** No em dashes in the workflow, methodology or report template.
- **Versioning guide.** Playbook releases have no fixed schedule.
- **Versioning guide.** A later change in the same release can raise a command's unreleased version.
- **Changelog and FAQ.** The playbook release number is no longer described as SemVer.
- **`/pb-preflight` v1.7.0.** The comparison before a deploy no longer fills a caching host with the old content.
- **`/pb-claude-orchestration` v1.7.0.** Work given to a cheaper model comes back with the command it ran and its result.
- **`/pb-claude-orchestration` v1.7.0.** Raise effort before changing model tier.
- **`/pb-claude-orchestration` v1.7.0.** A lesson that recurs becomes a rule in CLAUDE.md, not MEMORY.md.
- **`/pb-claude-orchestration` v1.7.0.** A subagent's finding is confirmed on the code before it is acted on.
- **`/pb-claude-global` v2.15.0 and `/pb-claude-orchestration` v1.7.0.** The Haiku tier covers classification and extraction.
- **`/pb-claude-global` v2.15.0.** The tag rule asks for green CI on the commit you tag, not on the merge commit.
- **`/pb-claude-global` v2.15.0.** No longer asks for a monthly regeneration.
- **`/pb-handcraft` v1.7.0.** A lens exit asks whether the check ran, not whether it caught something.
- **Nine commands** (`/pb-commit` v2.4.1, `/pb-cycle` v1.3.1, `/pb-forge` v1.12.0, `/pb-plan` v2.2.2, `/pb-review` v2.9.0, `/pb-settle` v1.3.0, `/pb-sketch` v1.1.2, `/pb-spec` v1.2.3, `/pb-start` v2.3.4). Advice for other tools lives in `docs/using-with-other-tools.md` only.
- **`/pb-claude-global` v2.15.0.** Suggesting a `/pb-*` command is allowed; implying that one ran is not.
- **`/pb-claude-global` v2.15.0.** Drops the Preamble line its bullets repeat.
- **`/pb-forge` v1.12.0.** Four explanatory paragraphs removed; Resumption moved into The Arc Cursor.
- **`/pb-forge` v1.12.0.** A fix no available machine can test goes to you marked unrun and lands on your yes.
- **`/pb-forge` v1.12.0.** At the re-review cap, a fresh agent reads the last fix before the stop.
- **`/pb-forge` v1.12.0.** Signoff is by a reviewer who wrote none of the text.
- **`/pb-forge` v1.12.0.** Execute stops when the premise of a ruling changes.
- **`/pb-forge` v1.12.0.** Each fix commit passes the project's full commit gate.
- **`/pb-forge` v1.12.0.** A falsifier names what the owner wants and what it costs them.
- **`/pb-forge` v1.12.0.** A stop opens with what changes for you.
- **`/pb-forge` v1.12.0.** Code review runs with `--include-nits`, which newer models need to report minor findings.
- **`/pb-huddle` v1.12.0.** One seat always opposes the orchestrator's own proposal, starting with its premise.
- **`/pb-huddle` v1.12.0.** Persona file paths are looked up before the brief is written.
- **`/pb-huddle` v1.12.0.** The brief names each auto-loaded file changed this session.
- **`/pb-commit` v2.4.1, `/pb-forge` v1.12.0, `/pb-handcraft` v1.7.0, `/pb-plan` v2.2.2 and `/pb-review` v2.9.0.** Codex and Pi list each with a line that says its job.
- **`/pb-pause` v1.13.0.** The pause note lists each credential by name and place, never its value.
- **`/pb-handcraft` v1.7.0.** A draft report or email file holds only what is sent.
- **`/pb-pause` v1.13.0.** Deep mode refreshes the memory index's current-state block.
- **`/pb-preflight` v1.7.0.** Covers a canary a pre-commit hook refuses and a rollback older than GitHub's 30-day re-run limit.
- **`/pb-release` v1.7.0.** A security line in release notes says what is enforced, never what is deferred.
- **`/pb-review` v2.9.0.** A finding that names a class is searched for elsewhere, and new tests run once without CI's marker filter.
- **`/pb-git-hygiene` v1.1.2.** A secret hook scans added lines only, and `core.hooksPath` can shadow installed hooks. Names two key formats gitleaks does not match.
- **`/pb-evolve` v2.2.0.** Adds a prompt audit, and a full second read for notes rejected as a group.
- **`/pb-think` v2.2.0 and `/pb-llm-guidelines` v1.4.2.** Refine mode is a checklist, not three scripted passes, and ideation has no option quota.
- **`/pb-claude-project` v1.6.0.** A `## Custom (Manual)` line that is now false changes only on your yes.
- **`/pb-release` v1.7.0.** With no service, the watch ends when `/pb-preflight` 6.2 says.
- **`/pb-ship` v1.4.0.** Every versioned release but XS/S-tier runs the full review suite.
- **`/pb-release` v1.7.0, `/pb-ship` v1.4.0 and `/pb-deployment` v1.1.1.** A tagged hotfix ships what production runs plus the fix, and asks first when main holds more.
- **`/pb-incident` v1.1.1.** A config file fix ships as a hotfix, through `/pb-ship`'s Escape Hatch.
- **`/pb-context-review` v2.4.4.** A direct edit to a CLAUDE.md goes under `## Custom (Manual)`.
- **`/pb-ship` v1.4.0 and `/pb-release` v1.7.0.** Every hotfix gets one relevant review and an approved PR (working alone, your own review stands in for the approval), and the next release runs the full suite.

### Fixed

- **Threat-hunt workflow.** Search hits reach their audit group, failed passes are named, and a finding is confirmed only on two votes.
- **`scripts/install.sh`.** A failed or interrupted update keeps the installed gate hook, and the skip message for an edited copy no longer says to move it aside.
- **`scripts/uninstall.sh`.** Says to remove the settings entry for the gate hook before its copy.
- **`/pb-claude-project` v1.6.0.** Imports a root `AGENTS.md`, which Claude Code stops reading once a CLAUDE.md exists.
- **`/pb-claude-orchestration` v1.7.0.** An omitted subagent model is inherited, not opus.
- **`/pb-resume` v1.14.1.** Proposes a rebase and no longer runs it.
- **`/pb-pause` v1.13.0.** The short-break sample no longer pushes.
- **`/pb-review` v2.9.0.** The sample no longer defers untested failure paths.
- **`/pb-claude-project` v1.6.0.** An override is worded as replacing the global rule, because nothing enforces precedence.
- **`/pb-ship` v1.4.0, `/pb-release` v1.7.0, `/pb-deployment` v1.1.1, `/pb-resume` v1.14.1 and `/pb-context` v1.1.1.** CI is read for this commit, not from the newest runs.
- **`scripts/install.sh`.** Leaves a same-named link into another folder or clone alone and says where it points, and how to switch clones; a dangling link is still replaced.
- **`scripts/install.sh`.** The message about a differing gate hook gives a command to compare the two copies and says when to keep yours.
- **`/pb-release` v1.7.0.** The flow diagram names the steps the command has.
- **`/pb-release` v1.7.0.** The sign-off names the review command behind each line, and a skipped review is marked skipped.
- **`/pb-claude-project` v1.6.0.** Regenerating keeps the `AGENTS.md` import.
- **`/pb-claude-project` v1.6.0.** Stops when `.claude/CLAUDE.md` is a link to `AGENTS.md`, and leaves out Commands when an imported or symlinked `AGENTS.md` holds them.
- **`/pb-claude-project` v1.6.0 and `/pb-claude-global` v2.15.0.** The checklist accepts a `## Custom (Manual)` line you approved changing.
- **`/pb-git-hygiene` v1.1.2.** The pre-commit sample no longer blocks on a private key already in the file, and the `.gitignore` sample covers PuTTY keys.
- **`/pb-git-hygiene` v1.1.2.** The audit finds key and secret files that were committed and later deleted, or whose path git quotes. The `.gitignore` sample no longer ignores SOPS files or `.env.example`.
- **`/pb-secrets` v1.1.1.** The `.gitignore` sample covers every `.env.*` file but `.env.example`.
- **`/pb-desk` v1.1.0, `/pb-git-hygiene` v1.1.2 and `/pb-secrets` v1.1.1.** The key-file lists cover `.p12`, `.pfx`, `.ppk`, `.jks`, `.keystore` and `.ovpn`, and the `.gitignore` samples cover `id_rsa`, `id_dsa`, `id_ecdsa` and `id_ed25519`.
- **`/pb-think` v2.2.0.** The ideation sample no longer asks for 15 options.
- **`/pb-ship` v1.4.0 and `/pb-release` v1.7.0.** Shipping no longer stops for CI that runs only on the PR, or only after the merge.
- **`/pb-ship` v1.4.0 and `/pb-release` v1.7.0.** The CI check reads CI outside GitHub Actions and runs that failed to start or wait for approval, before the merge, the deploy dispatch and the tag.
- **`/pb-release` v1.7.0.** In the CI check a skipped run no longer stands in for an earlier one, and a deploy alone is not green.
- **`/pb-ship` v1.4.0.** The Escape Hatch also runs the type check.
- **`/pb-ship` v1.4.0.** The merge gate needs a check that tests, not only one that passed.
- **`/pb-claude-global` v2.15.0.** Stops in any tool but Claude Code.
- **`/pb-huddle` v1.12.0.** Quick mode says to read each persona file.

## [v2.39.0] - 2026-12-23

v2.39.0 adds `/pb-desk`, stops three commands from printing secrets, and closes a gap in the gate hook.

**After upgrading:** `git pull`, re-run `scripts/install.sh` to link `/pb-desk` and update the gate hook, and regenerate the global CLAUDE.md with `/pb-claude-global`.

### Security

- **`/pb-git-hygiene` v1.1.1 and `/pb-threat-hunt` v1.2.1.** The secret-scan samples and the config-drift sweep no longer print secret values; rotate any they printed. The scan samples need `jq`, and their exit status does not report a finding.
- **Gate hook.** Asks when `-R` follows the group in a gated `gh` command (`gh pr -R o/r merge`), which passed silently, and on more `gh` and `wrangler` write and credential commands.

### Added

- **`/pb-desk` v1.0.0.** A private GitHub repo for hand-written state a project's repo does not keep, with guard and drill scripts in `scripts/desk/`.

### Changed

- **`/pb-forge` v1.11.0.** Fixes are committed before re-review, with no hold for signoff; code review runs from a fresh agent; a release is reviewed over its whole range.
- **`/pb-claude-global` v2.14.0.** New rules on evidence, independent review, cleanup, one track at a time and prose format; a project's own register wins where it conflicts.
- **`/pb-claude-project` v1.5.0.** Drops lines the global file already carries that add nothing for the project; a `## Custom (Manual)` line is shown, never dropped.
- **`/pb-claude-orchestration` v1.6.0.** Long runs save each item as it lands; a subagent's brief names what it may create.
- **`/pb-huddle` v1.11.0.** Seats resume across rounds; the brief carries the user's rulings verbatim.
- **`/pb-settle` v1.2.0.** A ruling given with the request stops only on a gap. A release gets forge's finders on its whole range.
- **`/pb-resume` v1.14.0.** Names `/pb-settle` when items need a ruling, not by count.
- **`/pb-pause` v1.12.0.** Carries an unsurfaced recap forward; offers `/pb-desk` when private files have no backup, and runs a desk's steps last.
- **`/pb-preflight` v1.6.0.** The post-deploy watch lasts while there is a signal; 3.1 no longer diffs config, which could print secrets: rotate any it printed.
- **`/pb-release` v1.6.0.** Checks the CHANGELOG and notes against the diff, and a Go module path's major against the tag.
- **`/pb-ship` v1.3.1.** Reads CI's status and conclusion, not a watcher's exit code.
- **`/pb-standards` v1.4.1.** A project's own register wins only where it conflicts.
- **`/pb-evolve` v2.1.2 and `/pb-context-review` v2.4.3.** The evolve cycle is scoped to a playbook checkout or fork.
- **`/pb-review-hygiene` v2.2.1.** The review owes a twice-kept guard its recorded reason.
- **`/pb-documentation` v1.2.1.** The Definition of Done rule covers any multi-step procedure, not only commands.
- **`/pb-review-playbook` v1.1.1.** Systemic patterns are recorded where the project keeps its notes.
- **`/pb-clara-curator` v1.1.2, `/pb-llm-guidelines` v1.4.1, `/pb-plan` v2.2.1, `/pb-review-code` v2.4.2, `/pb-review-comprehensive` v3.0.2 and `/pb-todo-implement` v1.4.1.** Wording.

## [v2.38.0] - 2026-11-20

v2.38.0 renames the simplicity persona, checks incoming work instead of presuming it correct, and adds a release-retention offer to `/pb-release`.

**After upgrading:** `git pull`, then re-run `scripts/install.sh` to link `/pb-adam-simplicity` and prune `/pb-grug-simplicity`, and regenerate the global CLAUDE.md with `/pb-claude-global`.

### Breaking

- **`/pb-adam-simplicity` v2.0.0.** Renamed from `/pb-grug-simplicity`. The fence section folds into the moves, the demo section is cut, and a sixth move says when no smaller design exists.

### Changed

- **`/pb-pause` v1.11.1 and `/pb-context-review` v2.4.2.** Step 3a suffixes the time to a taken archive name; an archive is never overwritten.
- **`/pb-preflight` v1.5.0.** 4.4 checks that a scheduled watcher's last run falls within its age bound, not only that its alert reaches a human.
- **`/pb-claude-global` v2.13.1.** The tag message leaves out what a release workflow adds from the tag; merge, tag, release, publish, deploy and pushes to the default branch or with tag flags are asked for one at a time by default, and share a numbered list only when the user's message being answered asks, each as its own item.
- **`/pb-huddle` v1.10.1.** The simplicity seat is `/pb-adam-simplicity`. The brief names the whole surface under review and every item the ask names; each seat has a timebox and returns what it has when it runs out; routes offered on a security finding each state who stays exposed, and until when.
- **`/pb-clara-curator` v1.1.1.** The Boundary names `/pb-adam-simplicity`.
- **`/pb-linus-agent` v1.6.1.** The Boundary names `/pb-adam-simplicity`.
- **`/pb-alex-infra` v1.5.1.** The Boundary names `/pb-adam-simplicity`.
- **`/pb-forge` v1.10.1.** Closing the cursor replaces the stage word with `SHIPPED` and leaves the log. A reviewer's record is its findings, not its transcript; vet lenses are briefed with the hard constraints.
- **`/pb-settle` v1.1.0.** A DONE ruling checks that the failing session lacked the cited text and names the commit or release it read. A DEFER states what waiting costs; a step in another tool's UI is checked for the user's access first; a sound note can still be rejected for fit.
- **`/pb-jordan-testing` v1.7.0.** Seeing a test fail is not enough when it shares the code's reading; one test per behaviour takes its expected result from the spec or the bug report.
- **`/pb-review-code` v2.4.1 and `/pb-resume` v1.13.1.** Their pointers to `/pb-review-incoming` no longer say incoming content is trusted or usually sound.
- **`/pb-release` v1.5.0.** Step 3.5 offers to delete releases past the newest N once the watch ends without a rollback: 10 unless the project's `CONTRIBUTING.md` sets its own, each delete asked for alone, Latest and a needed security line skipped, a release with assets stopped on, N below 1 or more than one past N stopped on, never `--cleanup-tag`.
- **`/pb-review-incoming` v1.3.0.** Incoming work is checked, not presumed correct: evidence is rerun, fit is judged against written text, and declarations are read at the scope's base. Edits to what runs or loads unasked, to commands or skills that change what a session may do, and to gates are security signals; any secret in the batch is rotated.
- **`/pb-threat-hunt` v1.2.0.** Step 4 tests each input by its sink and keeps every payload off the real network and DNS; rows 13-16 run only in a test with the resolver and dialer stubbed, and row 16 tests rebinding with two stub resolver answers in place of a public wildcard name.
- **`/pb-tavis-security` v2.1.0.** A proof runs inside the brief's rules: an address, IP or hostname form goes to the parser, the validator or a stubbed resolver and dialer, never connected to or resolved for real.
- **`/pb-greenfield` v2.1.0.** A multi-step first build starts with `/pb-forge`.

## [v2.37.0] - 2026-11-13

v2.37.0 rewrites six personas around what each one checks, adds a tenth persona and `/pb-settle`, and renames the security persona.

**After upgrading:** `git pull`, then re-run `scripts/install.sh` to link `/pb-tavis-security` and prune `/pb-travis-security`.

### Breaking

- **`/pb-tavis-security` v2.0.0.** Renamed from `/pb-travis-security`. The defense is reviewed as attack surface; the route to `/pb-jordan-testing` is whether the tests would catch the exploit, in place of coverage as a metric.

### Added

- **`/pb-settle` v1.0.0.** Rules on every leftover a resume surfaces and stops at a stated clean baseline before new work starts.
- **`/pb-grug-simplicity` v1.0.0.** A tenth persona: asks whether the machinery is needed and puts the smaller design on the table.

### Changed

- **Docs.** `docs/why-we-build-playbooks.md` lists security among the review perspectives and points at `/pb-review-comprehensive` for how they combine; the integration guide drops the count of five paired personas.
- **Tooling.** Tests hold the `/pb-huddle` roster line to the suite's persona list, and every persona to one identical lens-output line.
- **`/pb-forge` v1.10.0.** The vet reads prior rulings, and its scratch copies never use `git stash`; replacement text it did not test goes back to it, the user's included; a finding on what a sentence says, after a fix already reworded it, is a design question unless a check settles it; the CHANGELOG cut gets handcraft and a register check.
- **`/pb-huddle` v1.10.0.** The brief carries the ask verbatim and the project's constraints, and asks for coverage, not a ranking by cost; a panelist reads its persona file from disk; an agreeing panel seats an opposition against the agreement; the roster seats `/pb-grug-simplicity`, who joins any panel whose proposal adds a part, and the Opposition seat fires in both directions.
- **`/pb-jordan-testing` v1.6.0.** Rewritten around the method: map the diff, trace the nil, empty and error paths, break the code and watch the suite; samples, checklist and coverage thresholds removed; load testing and recovery routed out of lane; a lens gives three observations at most.
- **`/pb-sam-documentation` v1.5.0.** Rewritten around the reader: who they are, what they came to do, which of four kinds of document that makes it, and where they first get stuck; sample documents, checklist and word-count thresholds removed; a lens gives three observations at most.
- **`/pb-maya-product` v1.5.0.** Rewritten around five questions; evidence means observed behaviour, not a survey percentage; viability added; samples, checklist and the MVP timebox removed; interface craft routes to `/pb-elena-design`; a lens gives three observations at most.
- **`/pb-kai-reach` v1.3.0.** Rewritten around the path from the work to the person who must act; samples and checklist removed; wording routes to `/pb-sam-documentation`; a lens gives three observations at most.
- **`/pb-alex-infra` v1.5.0.** Rewritten around the failure walk; checklist and rejection thresholds removed; secrets, performance tuning and recovery objectives routed out of lane; a recovery that costs more than the failure it covers is a finding; the Boundary tells him apart from `/pb-grug-simplicity`.
- **`/pb-elena-design` v1.1.0.** Adds feedback and the empty, loading and error states, a method line, an evidence clause, the Comment Register and the three-observation lens; affordance wording becomes signifiers.
- **`/pb-clara-curator` v1.1.0.** Adds the carrying-cost pass and its evidence; a deletion needs the use the thing served; huddle roles are read from `/pb-huddle`; the three-observation lens; the Boundary tells her apart from `/pb-grug-simplicity`.
- **`/pb-linus-agent` v1.6.0.** Rewritten around four moves (remove the special case, data before code, never break a caller, show the code) and a way to choose between options; security review moves to `/pb-tavis-security`; samples, checklist and reviewee guidance removed; he names bugs outside his lane and their owner; the Boundary tells him apart from `/pb-grug-simplicity`.
- **`/pb-review-comprehensive` v3.0.1.** The security persona is `/pb-tavis-security`; it takes the security role in the hardening pair and the conflict example, and joins Phase 2 when a change crosses a trust boundary.
- **`/pb-design-rules` v1.3.3.** Fail at the Source points to `/pb-linus-agent` for swallowed errors; Clarity Before Speed points to `/pb-performance` for measurement.
- **`/pb-resume` v1.13.0.** Step 4 reads `todos/inbox/`; a job the user runs between sessions is read from its live state before the notes; Step 5 names `/pb-settle` unless the proposal is empty or one or two obvious items.

## [v2.36.0] - 2026-11-06

v2.36.0 puts one daily loop in every command and doc, fixes samples that failed when run, and settles rules that two commands stated differently.

**After upgrading:** `git pull`, then regenerate `~/.claude/CLAUDE.md` with `/pb-claude-global`.

### Changed

- **Docs.** One daily loop (`/pb-start`, code, `/pb-review`, `/pb-pr`) on the landing page, FAQ, guides and workflow maps, with hygiene and test reviews periodic; the integration guide is half its length.
- **Versioning.** `docs/command-versioning.md` defines a breaking change as one that removes something a caller invokes or cites; removed sections and examples are minor.
- **Self-description.** README, `llms.txt` and the reference site open with "Structured Markdown commands for AI-assisted development."
- **Book site.** The review chapter names the specialist lanes.
- **Tooling.** `analyze-playbook-context.py` counts a branch's own commits from the default branch; the Related Commands list in front matter and body must match, in order.
- **CI.** `deploy-book.yml` installs wrangler in a step without the Cloudflare token and checks out without persisted credentials.
- **`/pb-what-next` v2.1.0.** The commit count is the branch's own commits since the default branch; Example Output is a real run; Recommended Workflow is the daily loop.
- **`/pb-start` v2.3.3.** The ritual ends at `/pb-pr`, and Related lists it.
- **`/pb-review` v2.8.2.** The ritual line ends at `/pb-pr`.
- **`/pb-cycle` v1.3.0.** The manual path in the ritual; the commit subject is checked against the register.
- **`/pb-commit` v2.4.0.** Points at the global register and checks the drafted message before committing.
- **`/pb-pr` v1.2.0.** The small-PR body is one sentence of what, plus upgrader impact; title and body are checked before the PR opens.
- **`/pb-ship` v1.3.0.** Phase 3 runs `/pb-preflight`; peer review is `/pb-review-code`; the Integration section is gone.
- **`/pb-release` v1.4.0.** The tag message is the release title; the deploy is dispatched on main and its run at HEAD verified before tagging; one post-deploy watch of at least 15 minutes.
- **`/pb-forge` v1.9.0.** Peer and Land check their drafted text; a change pulled from an unpushed release is rebuilt out of it; a vet TAKE on a sample, flag or claim carries text the vet ran, applied verbatim, and one the vet cannot run is deferred.
- **`/pb-huddle` v1.9.0.** A ruled command is dry-run against the untouched base; re-huddle messages each agent once, naming changed files.
- **`/pb-handcraft` v1.6.1.** Text drafted after the pass is checked by the step that drafts it.
- **`/pb-claude-global` v2.13.0.** The register covers tag messages and CHANGELOG entries, sets defaults in place of length ceilings, and has the drafting step check its own text.
- **`/pb-claude-project` v1.4.4.** The skeleton names `/pb-guide` in place of the retired `/pb-guide-[lang]`.
- **`/pb-claude-orchestration` v1.5.2.** Harness Reality drops model versions and prices; examples name the commands' real model hints.
- **`/pb-context` v1.1.0.** The SDLC flow names the daily loop and hands releases to `/pb-release`.
- **`/pb-context-review` v2.4.1.** Pause entries are archived at each pause.
- **`/pb-pause` v1.11.0.** Step 3 archives old entries before writing the new one; the Integration section is gone.
- **`/pb-resume` v1.12.0.** Step 0c sends durable notes to the homes `/pb-pause` names.
- **`/pb-todo-implement` v1.4.0.** The Integration section is gone; its directory layout stays as its own section.
- **`/pb-guide` v3.1.0.** The Integration section is gone; §5 names the daily loop.
- **`/pb-standards` v1.4.0.** A fresh repo's first commit is the one exception to never `git add .`; `/pb-cycle` is the manual path.
- **`/pb-design-rules` v1.3.2.** PR review routes to `/pb-review-code`.
- **`/pb-preamble` v1.2.0.** Section VII (quotes from other commands) removed; later sections renumber.
- **`/pb-documentation` v1.2.0.** The Level 5 sample is a process doc that sends releases to `/pb-release`; Compose commands use `docker compose`.
- **`/pb-new-playbook` v2.1.3.** Naming examples use real commands; the claim about other tools' subagents is gone.
- **`/pb-evolve` v2.1.1.** Step 3 names the trend measures; their values live in the cycle record.
- **`/pb-patterns` v3.0.1.** Saga failure handling points at `/pb-patterns-distributed`.
- **`/pb-patterns-deployment` v2.0.1.** Canary and rolling are chosen by evidence and compatibility; the risk column matches the headings.
- **`/pb-patterns-security` v2.0.1.** Password hashing lists argon2id, scrypt and bcrypt; environment variables deliver secrets, never store them.
- **`/pb-calm-design` v1.4.0.** Integration with Playbook section removed.
- **`/pb-deprecation` v1.1.0.** Integration with Playbook section removed.
- **`/pb-performance` v1.2.0.** Integration with Playbook section removed.
- **`/pb-observability` v1.1.0.** One 5xx threshold; resource alerts use the `/pb-sre-practices` table; PromQL is five valid SLO queries; tracing uses OpenTelemetry over OTLP.
- **`/pb-sre-practices` v1.1.0.** Page response times are `/pb-incident`'s; its capacity table holds the thresholds other commands cite; escalation runs on acknowledgment.
- **`/pb-incident` v1.1.0.** VP Engineering is told at SEV-1 declaration; the postmortem follows per-severity timing; unsourced percentages are dropped.
- **`/pb-dr` v1.1.0.** One verification cadence; point-in-time recovery restores the base backup first; Object Lock uses COMPLIANCE mode.
- **`/pb-deployment` v1.1.0.** Rollback triggers on `/pb-preflight` 6.2's threshold; the Compose deploy tags each build and rollback runs the previous tag without a rebuild; the smoke test reads a write back.
- **`/pb-preflight` v1.4.0.** 1.1 scans full history once, then new commits; 4.2 sets the production log level at info or above; the static byte check is 4.3s.
- **`/pb-maintenance` v1.0.1.** `VACUUM FULL` only after measured bloat, `pg_repack` preferred.
- **`/pb-server-hygiene` v1.0.1.** Docker usage is inspected before any prune; thresholds and restore cadence come from `/pb-sre-practices` and `/pb-dr`.
- **`/pb-alex-infra` v1.4.0.** Examples cut to one failure-mode line per category; images pinned.
- **`/pb-secrets` v1.1.0.** Environment variables deliver secrets, never store them; SOPS files are `*.enc.env`; key rotation is `updatekeys` then `sops rotate`, and the removed key still decrypts git history.
- **`/pb-hardening` v1.1.0.** Docker-published ports bypass UFW, with what to do about it; the Redis password comes from a mounted secret; SSH is verified with `sshd -T`.
- **`/pb-security` v1.4.0.** The SSRF example checks every resolved address and connects to the one it checked; password rules follow NIST SP 800-63B.
- **`/pb-logging` v1.2.0.** Defines PII for logs; samples log `user_id`, not email; the JSON formatter keeps `extra=` fields and tracebacks.
- **`/pb-testing` v1.1.0.** The second pyramid is removed; mutation, contract and chaos sections are cut to tool names.
- **`/pb-jordan-testing` v1.5.0.** Examples use a real test database and mock only external services; signup hashes with bcrypt.
- **`/pb-review-tests` v2.2.1.** Speed thresholds are labelled examples; the example tracks critical-path coverage toward 100%.
- **`/pb-review-code` v2.4.0.** Integration with Playbook section removed.
- **`/pb-review-microservice` v1.2.0.** Example code cut; each section keeps its question and checklist.
- **`/pb-voice` v2.3.1.** The companion-script line says it needs a playbook clone.
- **`/pb-threat-hunt` v1.1.1.** Step 11 counts six report fields; two search patterns are fixed.
- **`/pb-greenfield` v2.0.2.** The first-commit check reads staged names before committing.
- **`/pb-zero-stack` v3.3.0.** Phase A needs no account: the live CSP check moves to Step 10, and full-tier Worker and cron deploy in Phase B; Budget Math links the vendor limit pages.
- **`/pb-repo-organize` v1.0.1.** Step 3 moves root docs with `git mv` and keeps README, LICENSE, CLAUDE and AGENTS files at the root.
- **`/pb-repo-docsite` v1.1.0.** Appendix B is one SHA-pinned workflow with an SSG table; the link check runs on the deployed site.
- **`/pb-repo-readme` v1.1.2.** The License section reads the license name from LICENSE.
- **`/pb-repo-polish` v1.1.0.** The fleet view scores each repo live, with no audit-history columns.
- **`/pb-repo-enhance` v1.1.1.** The workflow diagram shows Phase 5 Verify.
- **`/pb-repo-blog` v1.0.2.** One outline; the duplicate example outline and the Value Proposition section are removed.
- **`/pb-team` v1.1.0.** Meeting samples match their cadence; the Integration section is gone.
- **`/pb-onboarding` v1.2.0.** One PR ladder throughout; the Integration section is gone.
- **`/pb-knowledge-transfer` v1.3.1.** The hotspot commands skip the blank lines `git log` emits; Related says what each link is for.
- **`/pb-setup` v1.1.0.** Quick Setup Script removed; Claude Code DX shows the `settings.json` wiring `install.sh` leaves to you.
- **`/pb-update` v1.1.0.** Tiers are tracked, named and platform; pip goes through a venv or pipx; the update script loads nvm and reports failures.
- **`/pb-doctor` v1.1.1.** Disk thresholds match the check; the memory summary prints GB.
- **`/pb-storage` v2.1.0.** The Everything block is one line; the Docker dry run uses `docker system df -v`; the header names the recovery tiers.
- **`/pb-ports` v1.1.0.** Every kill goes through one escalation on the listener only; the kill shortcuts and the `killport` alias are gone.
- **`/pb-git-hygiene` v1.1.0.** The ignored-file check, gitleaks, filter-repo and fresh-start samples are fixed; the CI sample has a trigger, a read-only token and `pull-requests: read`; pre-commit installs through pipx.
- **`/pb-gha` v1.1.0.** Integration with Other Commands removed; Related adds `/pb-review-tests`.

### Removed

- **`docs/command-changelog.md`.** CHANGELOG.md is the one record of command version changes.
- **Integration sections** (Integration with Playbook and its variants), from 25 commands.

## [v2.35.0] - 2026-11-05

v2.35.0 tightens the CI behind both sites and updates four commands. Workflow tokens are scoped to the job that needs them, every action and the tools that build and deploy the sites are pinned, and the book says where its page-view counts go.

**After upgrading:** `git pull` is enough.

### Security

- **CI token scope.** `deploy-docs.yml` grants `contents: read` at the workflow level; `pages: write` and `id-token: write` move to the deploy job, and `configure-pages` is gone. `deploy-book.yml` gets `contents: read`.
- **Pinned CI inputs.** Every action is pinned to a commit SHA, its tag as a comment. The mdbook and mdbook-mermaid downloads are checked by sha256 before extraction; neither project publishes sums, so these are GitHub's asset digests recorded at pin time: they catch a later swap of the asset, not a bad first upload. wrangler is pinned to 4.151.3; its transitive dependencies still resolve fresh on every run.

### Changed

- **`/pb-pause` v1.10.0.** Step 0 names three homes: `todos/` for session state, `docs/` for durable public notes, a private repo for durable private ones. New Step 3c copies whatever a lasting note links to in the session scratch directory into `todos/` before the directory goes. Spaced double hyphens become colons or parentheses.
- **`/pb-preflight` v1.3.0.** 1.1 counts a zero only after the same scan reports a generated canary, on a throwaway branch and in a copy of the artifact.
- **`/pb-forge` v1.8.0.** The arc cursor carries the after-Land list: every step the plan defers to Land or the cursor's close.
- **`/pb-setup` v1.0.1.** The nvm installer pin moves from v0.39.0 to v0.40.8.
- **Book site.** The six pages that load the Cloudflare Web Analytics beacon say so in the footer.

## [v2.34.0] - 2026-11-05

v2.34.0 rules every harvested feedback note, retires four commands into the hubs that cover them (116 to 112), and moves the convention guards onto a markdown parser. The gate hook asks where it cannot read a command segment, install no longer deletes a user's own skill directory or script, and the CI-green check before a tag lives in one place.

**After upgrading:** `git pull`, then re-run `scripts/install.sh`: it prunes the four retired command links and replaces an unedited hook copy, which carries the security fix below. Regenerate `~/.claude/CLAUDE.md` with `/pb-claude-global` (v2.12.0). Running the tests: `python3 -m pip install pytest pyyaml markdown-it-py==4.0.0`.

### Breaking

- **`/pb-review-comprehensive` v3.0.0.** Multi-Perspective Reviews names each lens pair (Alex and Jordan, Maya and Sam, Alex and Linus) and how the pair breaks a tie; the three wrapper reviews are retired into it. Security-critical code goes to `/pb-travis-security`, and `/pb-linus-agent` is described as the correctness lens.
- **`/pb-patterns` v3.0.0.** `/pb-patterns-cloud` is retired: the hub's selection tree and Related list drop it.
- **Four commands retired:** `/pb-review-backend`, `/pb-review-frontend`, `/pb-review-infrastructure` and `/pb-patterns-cloud` (see Removed). Their installed links dangle until `scripts/install.sh` is re-run.

### Security

- **Gate hook fails closed where it cannot read a segment.** When a command holds `$(`, a backtick, a backslash, an unbalanced quote or a redirection `&`, a rule that needs its later words in one segment (`git reset --hard`, `git clean -f`, `gh api` writes, `wrangler deploy`) also asks when those words appear anywhere later in the line. The eight shapes listed as known misses in v2.33.0 now ask.

### Added

- **Public posture guards that run in CI.** A tracked file with any user's home path fails, with or without a trailing slash (the existing check only knew this runner's), and a book page that loads a script from a host not on the list fails.
- **Every new command needs a Mindset that cites `/pb-preamble` or `/pb-design-rules`.** A test reads it from a heading or bold label named Mindset, in that block's own text; the 46 commands without one sit in a shrink-only baseline.
- **Bare fence openers only shrink.** A fence with no info string is the one shape the nesting guard cannot judge, so a test fails when a command gains one; the 530 existing ones (85 files) sit in a shrink-only baseline.

### Changed

- **`/pb-preferences` v1.0.1.** The setup time reads ~15 min, as the rest of the page and the README say.
- **`/pb-cycle` v1.2.2.** The tool-agnostic link resolves on the published site.
- **`/pb-start` v2.3.2.** The tool-agnostic link resolves on the published site. The scope questions are "a few" (the page lists six), the Quick Start takes 2 minutes as the page says elsewhere, the background watcher it claimed is gone, and the migration table keeps `/pb-cycle` and `/pb-review-code`, which still ship.
- **`/pb-spec` v1.2.2.** Spaced double hyphens replaced. The tool-agnostic link resolves on the published site.
- **`/pb-sketch` v1.1.1.** Spaced double hyphens replaced. The tool-agnostic link resolves on the published site.
- **`/pb-review-tests` v2.2.0.** A Common Problems row: a new check that fails on most of the codebase narrows its rule first, then baselines what is left as shrink-only debt, never as exemptions.
- **`/pb-documentation` v1.1.2.** Keep It Updated says a reference doc's claims are each definitionally stable or machine-checked, never in between: a claim nothing checks, a checklist included, outlives what it described.
- **`/pb-what-next` v2.0.2, `/pb-git-signals` v1.0.1.** Both run a script from `scripts/` that `install.sh` does not link, so an installed user without a clone could not run them; each now says it needs a playbook clone. `/pb-what-next` also drops its phase label and a stale footer date.
- **`/pb-commit` v2.3.2.** The message register only pointed at a section of the user's `~/.claude/CLAUDE.md`, which exists only if they ran `/pb-claude-global`; it now states the default inline and names where the full register comes from. The tool-agnostic link resolves on the published site.
- **`/pb-new-playbook` v2.1.2.** The Review command type suggested "opus + haiku", against the rule that haiku is never a command hint; it is opus.
- **`/pb-ship` v1.2.2.** Step 5.2 tagged and deployed inline, skipping the CI-green-on-this-commit gate `/pb-release` now checks; it runs `/pb-release` Phase 2-3 instead. The diagram listed `/pb-review-hygiene` twice, and `/code-review` is named as it is invoked; Phase 5's steps are renumbered, and the Escape Hatch runs `/pb-release` Step 2.3's CI check on the merge commit before `make deploy`, where it read the latest run on the branch (`--limit 1`). 730 to 695 lines.
- **`/pb-secrets` v1.0.1.** The leak response led with `git filter-branch`, which git itself now warns against, and prevention named `git secrets` while the rest of the playbook and this repo's CI use gitleaks. Both point to `/pb-git-hygiene` (filter-repo) and gitleaks; a rewrite comes after rotation, never instead of it. 612 to 591 lines.
- **`/pb-design-rules` v1.3.1, `/pb-preamble` v1.1.1.** Both said 17 rules where the corpus has 18 (Rule 18, Attention, joined as a fifth theme); the quick reference gains the Attention row and puts Transparency in Extensibility, and the docs that size the set say 18 rules, 17 classical plus Attention. "17 classical principles in four clusters" stays, since it is true. `/pb-preamble` also heads its five principles as five, puts Attention beside the four clusters, and names its three companion parts as shipped, not in progress.
- **`/pb-guide` v3.0.1.** The Integration section labelled phases by numbers that did not match the guide (§3 Architecture is §4, §9 Post-Release is §10, §5 Code Review matched no section). Each row now names a real section; §3 Requirements and §9 Documentation gain rows, CI/CD points to `/pb-gha`. The master-framework line says most commands, not all, implement a phase of the guide.
- **`/pb-onboarding` v1.1.0.** When Someone Leaves points to `/pb-knowledge-transfer`'s For the Departing Engineer, which supersedes its two checklists; the title drops "& Knowledge Transfer". The new-hire ramp stays: a fold into `/pb-knowledge-transfer` was read and rejected (about 400 of 493 lines are a ramp that command does not carry).
- **`/pb-review` v2.8.1.** After fixing feedback, the independent pass runs again on the fixes alone, from the commit before them, since a same-context recheck misses what the fix introduced. The footer's stale `v2.7.0` is gone. The tool-agnostic link resolves on the published site.
- **`/pb-context-review` v2.4.0.** Step 4 consolidates instead of trimming. Trimming shortens the longest paragraph and never asks whether an item still belongs; the growth is usually earned rules, so delete what is closed, move durable lessons to their own file and keep one index line each. The memory index line said "trim manually".
- **`/pb-release` v1.3.0.** The tag step checks CI on this exact commit first (full SHA; a short one lists nothing), reading each workflow's newest run so a cancelled-then-rerun workflow passes; no output or an unfinished run means wait, not green. This is the one CI check; the hotfix step and `/pb-ship` point at it. The release step publishes a draft left by a failed run or an org workflow instead of duplicating it, may keep the last N releases (`gh release delete`, never `--cleanup-tag`), and writes notes per the GitHub Artifact Register in place of a change-summary template. The hotfix CI check read the latest run (`--limit 1`), not this commit's. The release title placeholder is a name, and the register is named as `/pb-claude-global`'s.
- **`/pb-forge` v1.7.0.** Code-review takes explicit commit ranges (it forks and cannot make worktrees); a re-review whose findings are counterexamples to an approximating fix proposes the instrument change at round 1; a plan whose steps carry falsifiers is Execute's scope; Land first reads what the previous Land left (deploy runs, release notes if any, the traps its cursor logged), and release docs follow the final code commit; a tracked cursor's close commit comes after the tag. Three sections that restated rules stated above them are gone (the what-next comparison, When NOT to Use, Red Flags): 211 to 182 lines.
- **`/pb-calm-design` v1.3.1, `/pb-gha` v1.0.1, `/pb-usability` v1.1.1.** Links to the retired wrapper reviews point to `/pb-maya-product`, `/pb-alex-infra` and `/pb-review-comprehensive`; `/pb-calm-design` describes `/pb-maya-product` as it is, and `/pb-usability`'s spaced double hyphens are replaced.
- **`/pb-zero-stack` v3.2.1.** Its Related list drops the retired `/pb-patterns-cloud`. Step 6 delivered the CSP in a `<meta>` tag, which cannot carry its own `frame-ancestors` (and HSTS is header-only); it now ships in a Pages `_headers` file, which both scaffolds list and the Ship Gate checks on the live response. Deploys run from the workflow, not Pages' git integration, which nothing gates on a free private repo; the deploy secrets go in before the workflow merges, or its job waits on a repo variable.
- **`/pb-claude-global` v2.12.0.** A Denied commands guardrail: `rm` and some chained commands are denied in most sessions, so a plan works around it from the start and says up front when it ends in a delete; a denied call may have done part of its work, so check the state; durable writes come before cleanup that needs permission. The GitHub Artifact Register's Never write adds narrating the register itself and claims the diff does not prove; a new Never in public text line covers process trails and hard-wrapped prose, and, outside the project that ships them, internal tooling, personas, CLAUDE.md and `/pb-*` names. Regenerate `~/.claude/CLAUDE.md` to pick these up.
- **`/pb-llm-guidelines` v1.4.0.** Verify the referent, not a proxy: a claim of absence takes a second probe, an upstream claim reads `origin` after a fetch you saw land, a conclusion states its sample size, and pipes, background `tail` and progress-only watches are named. Prove the instrument can fail: a known-answer case, re-break the fix, assert the invariant, red on main once, isolated agent evals. A mutating command checks where and how often it runs (`cd`, paid re-runs, `python -B`). The Integration table, which repeated each section's coverage line, is gone; 135 to 130 lines.
- **`/pb-preflight` v1.2.0.** 4.3 on a static site captures the deploy's artifact during the run, and where the host edits responses strips the known injection before comparing (or compares a non-HTML asset). 4.5 listed `go list -m -u all` as a vulnerability audit; it lists outdated modules. It now names `govulncheck`, which also catches a vulnerable toolchain.
- **`/pb-handcraft` v1.6.0.** A re-run on the same artifact needs no fresh invocation: the lenses that flagged something read the changed strings, then the Final Re-Read reads the whole. Lens 2's record says whether the voice pass ran inline or as `/pb-voice`; Lens 4's exit names the Final Re-Read as what catches an insertion that changes its neighbour's meaning.
- **`/pb-huddle` v1.8.0.** A quick mode (the lead plus two lenses, inline); a panel whose agents are gone is re-briefed from the brief and per-round findings file on disk, which a re-huddle reads and still writes, its own brief included; late evidence against a closed ruling reopens it by re-huddle. The brief marks each fact measured or inferred and states the artifact's purpose, provenance, hard constraints, an interface's callers and the orchestrator's suspected misses, asking coverage rather than go/no-go. An opposition seat and a fresh-eyes seat replace the "agree too easily" row, and a panel that agrees easily without one seats it after the fact; the lead's close is fact-checked after a re-read of disk; findings land in counted buckets; a deletion owes concrete evidence; overriding approved copy or removing a reachable URL is held for the user.
- **Harvester ledger rows carry the note's text, and deferred rows come due.** A fifth column holds the text, and a row whose text does not hash to its key is exit 2. A `deferred` row names the quarter it comes due (`2027-q1`); from that quarter's first day it counts as undisposed (exit 1) until re-ruled, and the digest lists the whole deferred backlog from the ledger. Keys drop Unicode punctuation and keep symbols, so a dash-to-comma edit no longer re-presents a ruled note. `--today` sets the date the due check runs against. A four-column ledger is exit 2.
- **The convention guards and the validator read markdown with a parser.** Fences, code spans and the Related Commands section come from markdown-it-py (pinned 4.0.0 in CI), replacing the fence walker, the code-span regex and two open/close toggles. Same counts on every command and the same `<pre>` blocks as the built site; fences in block quotes, indented code, and a backtick fence whose info string holds a backtick now read as CommonMark renders them. Running the tests needs `pip install markdown-it-py==4.0.0`.
- **`/pb-evolve` v2.1.0.** Step 0 documents the text column, the quarter a deferral comes due, and the deferred backlog.

### Fixed

- **Getting started never mentioned `/pb-preferences --setup`**, the README's first step; it now follows install.
- **Stale counts in the docs:** two pages said 114 commands and CONTRIBUTING said 13 required fields (the schema has 11 of 17). They name the source instead of a number.
- **README:** the "three-command daily ritual" listed five steps, and "no breaking changes without a major release" said retirements could not happen; it now says a breaking change bumps the major version and is listed in the CHANGELOG and the command's `breaking_changes`.
- **The command index lacked 12 of 112 commands**, among them `/pb-preferences` (step one of the README), `/pb-forge`, `/pb-sketch`, `/pb-spec`, `/pb-preflight` and `/pb-threat-hunt`. A test now fails when a command does not lead its own row in `docs/command-index.md`.
- **`llms.txt` linked the command index at a URL that 404s.** It names the built page, and a test fails when a URL into the reference site names no page `mdbook/SUMMARY.md` builds.
- **`scripts/uninstall.sh` removes the skill and DX script links install made**, not only the command links, and says that the hook copy and its `settings.json` entry stay (removing the copy alone leaves settings calling a missing hook).
- **`scripts/install.sh` no longer deletes a user's own skill directory or overwrites their own `context-bar.sh` or `check-context.sh`.** A real file or directory where install would put a link is now skipped and named; before, a directory at `~/.claude/skills/<name>` was removed with `rm -rf`.
- **A punctuation- or markup-only edit no longer moves a review date.** The review-date guard compares a body's words, so a dash or fence-marker fix owes a version bump but not a `last_reviewed` move; a word edit that amends an already-bumped version's notes still owes one, and an uncommitted edit is checked before the commit. Seven commands stamped by such fixes in v2.32.0 carry their real review dates again: pb-design-language, pb-observability and pb-repo-blog (2026-02-09), pb-templates (2026-06-10), pb-sam-documentation (2026-07-13), pb-learn (2026-08-03), pb-repo-readme (2026-10-03); pb-documentation and pb-new-playbook were since reviewed.
- **The changed-command guards see a new command before `git add`.** An untracked file under `commands/` counts as added, so the dash, version-notes and body-change checks run on it pre-commit.

- **`check-links.py` passed links that 404 on the published site.** It resolved a root path (`/docs/...`) against the build root, but the reference site is served under `/playbook/`; a root path now passes only under book.toml's `site-url`, and an escaped sample in a code block is not read as a link. Seven such links in commands and guides are relative now.
- **The Related Commands count crashed on an empty list item** and counted a nested child twice; it counts an item by its own paragraph.
- **The harvester keyed a note that normalises to nothing**, which no ledger row can carry, and read a memory description from anywhere in the file; such notes are skipped, and the description comes from the front matter only.
- **Guides sent per-PR review to `/pb-review-hygiene`**, the periodic audit; they name `/pb-review-code`. Security routes to `/pb-travis-security`, family lists name only commands that ship, and getting-started teaches start, code, review.
- **The book and reference intro:** the design rules read as eighteen, seventeen classical in four clusters plus Attention; read times are as measured; the intro names a first command and links the command index and decision guide.

### Removed

- **`hooks/examples/patterns.json` and the three example patterns in `hooks/README.md`.** They read `$CLAUDE_FILE_PATH` and `$CLAUDE_COMMAND`; a hook gets its event as JSON on stdin, as the shipped gate does.
- **`/pb-review-backend`, `/pb-review-frontend` and `/pb-review-infrastructure`.** `/pb-review-comprehensive` names their lens pairs and how each pair breaks a tie. Re-run `scripts/install.sh` to prune the three links. Commands 116 to 113.
- **`/pb-patterns-cloud`.** A vendor service catalog (AWS, GCP, Azure) with no playbook-specific decision, and its execution limits drift. Re-run `scripts/install.sh` to prune the link. Commands 113 to 112.
- **The evolution snapshot, log, diff and trigger-detector scripts, their tests, and `docs/evolution-operational-guide.md`.** `/pb-evolve` 2.0.0 stopped calling them; `scripts/evolve.py` stays.

## [v2.33.0] - 2026-11-04

The evolve cycle gets its intake: a feedback harvester reads every repo's notes into one digest, and `/pb-evolve` 2.0.0 closes a cycle only when every key has a ruling. The gate hook now matches a normalised command, and install updates a hook copy you have not edited.

**After upgrading:** `git pull`, then re-run `scripts/install.sh`: an unedited hook copy is replaced, which carries the security fix below. Running `/pb-evolve` yourself: `python3 scripts/feedback-harvest.py --init` once per machine.

### Breaking

- **`/pb-evolve` v2.0.0.** Rewritten for one owner and many repos, 1,034 to 187 lines. Step 0 takes in harvested feedback, and the cycle closes only when `scripts/feedback-harvest.py` exits 0. Each release runs as one `/pb-forge` arc; push, tag and GitHub release are separately approved; rollback redeploys the previous tag. The quarterly calendar, Evolution Manager, snapshot, log and diff steps, report and dashboard templates, mkdocs and `pbai` are gone. `docs/evolution-operational-guide.md` is marked superseded.

### Security

- **Gate hook: case and line continuation no longer bypass it.** The command is lowercased and backslash-newline joined with a space before matching, so `GH pr merge`, `RM -rf`, `NPM publish`, `gh api -X post` and `rm \` + newline + `-rf` ask. If lowercasing fails, the hook asks.

### Added

- **Feedback harvester** (`scripts/feedback-harvest.py`). Collects bullets under a playbook-feedback heading in every `<root>/<org>/<repo>/todos/` and one item per Claude memory `feedback_*.md`, keys each on its normalised text, counts distinct repos per key, and writes a digest of keys the ledger (`todos/evolve/harvest-ledger.tsv`) has not dispositioned. A key whose named command changed its body and version since the note carries that version's notes as a hint. Scratchpad paths are never listed or opened, symlinks are never followed (each one met is listed), and git-tracked `todos/` files are skipped. Roots and private orgs come from an untracked `todos/evolve/harvest.toml` (`--init` writes it once, with the root derived from the checkout's location); notes from those orgs, or from a git repo nested under `todos/`, are flagged private. A test fails if a tracked file carries a name or root from that config, or a home path. Lines that start like the heading and are not one are listed as near misses, never keyed. Exit 0 all dispositioned, 1 new keys or a taken key seen again in a dated note, 2 no repo heading found, a malformed ledger, a repo or path that cannot be read, or any error; an incomplete harvest still writes its digest. A test fails if `/pb-pause`'s template heading stops matching the harvester.

### Changed

- **`scripts/install.sh` updates an unedited hook copy.** A `~/.claude/hooks/external-action-gate.sh` that matches a committed version of the hook is replaced; one that matches none is your edit and is still skipped. Without git or full history, it is skipped as before.

### Fixed

- **Gate hook: one command segment per rule.** A rule's later words must sit in the same segment as its command word, so `git clean -n && ls -lF` and `git reset --soft HEAD~1 && grep --hard x` no longer ask. A quoted `;`, `&` or `|` stays inside its segment. The segment is an approximation, and four shapes the old rule asked on now pass: an unbalanced or backslash-escaped quote, a backslash-escaped separator, a pipe inside `$()` or backticks, and a redirection such as `2>&1` before the later word. `tests/test_gate_hook.py` lists them.

### Removed

- **`last_evolved` front-matter field.** No tool read it. The schema lists `version`, `version_notes` and `breaking_changes` instead, and a test fails on any front-matter key the schema does not list.

## [v2.32.0] - 2026-11-04

The twelve pattern and ops commands are cut to decisions and gotchas, `/pb-guide` absorbs the Go and Python guides, and four new guards keep command prose and fences from drifting back.

**After upgrading:** `git pull`, then re-run `scripts/install.sh` to prune the retired `/pb-guide-go` and `/pb-guide-python` links.

### Breaking

- **`/pb-patterns-distributed` v2.0.0.** 1,136 to 252 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept. Saga idempotency dedupes on a request ID in the effect's transaction; the outbox writes in the state change's transaction and consumers dedupe by event ID; 2PC never rolls back after a participant commits; sagas stay short.
- **`/pb-patterns-db` v2.0.0.** 1,046 to 307 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept. Pool max times instances stays under max_connections less reserved slots; a PostgreSQL materialized-view refresh recomputes the whole view, CONCURRENTLY needs a unique index and a populated view, and refreshes run on a schedule, not per write.
- **`/pb-database-ops` v2.0.0.** 865 to 304 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept. Failover fences the old primary first and promotes the replica that received the most WAL; a backup counts once restored, with alerts on age and size; transaction pooling breaks session state; runbook fences render. Lag checks measure from the primary's current LSN, so unsent WAL counts.
- **`/pb-patterns-deployment` v2.0.0.** 1,076 to 163 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept. /pb-preflight and /pb-deployment own the checklists; /pb-database-ops owns expand/contract; a feature flag is removed with its dead branch once the rollout is stable.
- **`/pb-patterns-cloud` v2.0.0.** 872 to 222 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept. Cloud Run deploys from Artifact Registry; the unsourced cold-start figure is gone.
- **`/pb-patterns-security` v2.0.0.** 785 to 216 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept. OAuth code flow uses PKCE with S256 (RFC 9700); JWT verification pins the algorithm and rejects none (RFC 8725).
- **`/pb-patterns-frontend` v2.0.0.** 943 to 264 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept.
- **`/pb-patterns-api` v2.0.0.** 865 to 332 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept. PATCH is not idempotent in general (RFC 5789); the breaking-change list names type, error-format and endpoint removals.
- **`/pb-patterns-async` v2.0.0.** 715 to 222 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept.
- **`/pb-patterns-core` v2.0.0.** 658 to 191 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept. Repository says when not to use it.
- **`/pb-patterns-resilience` v2.0.0.** 572 to 191 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept. Retry only idempotent or keyed calls, outside the breaker and never on its rejection; token bucket is the default rate limiter.
- **`/pb-patterns` v2.0.0.** 388 to 101 lines: example code, walkthroughs and language sections removed; decisions, gotchas and when-to-use kept. The selection tree and Related list name every pattern family, pinned by a test; scaling points at /pb-patterns-deployment.
- **`/pb-guide` v3.0.0.** Appendix C, Language Gates: Go and Python commands for each gate, with ruff, govulncheck and pip-audit. /pb-guide-go and /pb-guide-python are retired into it. Coverage gates are tier minimums; Go compares the cover total with the tier.

### Added

- **Dash ratchet** (`TestDashRatchet`). Spaced double hyphens in command prose are counted per file against a shrink-only baseline (27 files, 257); a command whose body changes reaches 0. Fences count as CommonMark renders them, so a 4-backtick sample holding a nested block stays one fence. Inline code spans are exempt.
- **Line budget** (`TestLineBudget`). A command is capped at 600 lines, fence lines included; the 29 over it are baselined at their current length and may only shrink.
- **One version per `version_notes`** (`TestVersionNotesOneVersion`). A command bumped since the last tag has notes starting `v{version}:` and a space, naming no other version; earlier notes live in git and the CHANGELOG (`docs/command-versioning.md`). Commands not bumped keep their notes until their next bump.
- **Nested samples** (`TestNestedSampleFences`). A fence line with an info string inside a block it cannot close fails, as does a block left open at end of file: the outer fence needs more backticks than the block inside it. A bare inner opener reads as a closer and is not caught; every sample the scripted fix missed or misplaced had that shape. An info string on every opener would close the gap.

### Changed

- **`/pb-forge` v1.6.0.** Every stop where you rule carries forge's leans, vetted first: the lane lead rules on each lean against what it rests on, gaps it finds are fixed before the stop, and the stop names what changed. A check derived from the same rule as the work does not count as the vet. Body prose drops spaced double hyphens.
- **`/pb-standards` v1.3.1.** Technology-Specific Standards points Go and Python at `/pb-guide` Appendix C. Commit discipline drops its spaced double hyphen.
- **`/pb-claude-project` v1.4.3.** The Relevant Playbooks sample names `/pb-guide` in place of the retired `/pb-guide-python`. Nested samples use a 4-backtick outer fence, so they render as written. Body prose drops spaced double hyphens.
- **`/pb-new-playbook` v2.1.1.** Body prose drops spaced double hyphens. Nested samples use a 4-backtick outer fence, so they render as written.
- **`/pb-learn` v1.1.1.** Body prose drops spaced double hyphens. Nested samples use a 4-backtick outer fence, so they render as written.
- **`/pb-documentation` v1.1.1.** Nested samples use a 4-backtick outer fence, so they render as written.
- **`/pb-sam-documentation` v1.4.1.** Nested samples use a 4-backtick outer fence, so they render as written.
- **`/pb-templates` v1.0.1.** Nested samples use a 4-backtick outer fence, so they render as written.
- **`/pb-dr` v1.0.1.** The failover runbook fences the old primary before promotion and measures loss by WAL the replica received, not replay lag. Nested samples use a 4-backtick outer fence, so they render as written.
- **`/pb-design-language` v1.0.1.** Nested samples use a 4-backtick outer fence, so they render as written.
- **`/pb-observability` v1.0.1.** Nested samples use a 4-backtick outer fence, so they render as written.
- **`/pb-repo-blog` v1.0.1.** Nested samples use a 4-backtick outer fence, so they render as written.
- **`/pb-repo-readme` v1.1.1.** Nested samples use a 4-backtick outer fence, so they render as written.

### Removed

- **`/pb-guide-go` and `/pb-guide-python`.** Their gates are `/pb-guide` Appendix C, Language Gates. Re-run `scripts/install.sh` to prune the two links. Commands 118 to 116.

## [v2.31.0] - 2026-11-04

The external action gate ships as a tested hook, and the gate text lets one message approve a numbered list of exact commands.

**After upgrading:** `git pull`, then re-run `scripts/install.sh` to copy the hook to `~/.claude/hooks/` and add its `settings.json` entry (`hooks/README.md`); an existing copy that differs is skipped, so move it aside first. Regenerate `~/.claude/CLAUDE.md` with `/pb-claude-global` for the new gate text.

### Added

- **External action gate hook** (`hooks/external-action-gate.sh`). A PreToolUse hook on Bash that makes Claude Code show a permission prompt before a push, merge, release, publish, deploy, recursive delete or discard of uncommitted work, and names every rule a command matched. If it cannot read its input, it asks. `scripts/install.sh` copies it to `~/.claude/hooks/` and skips an existing copy that differs (your edit or an older install); you add the `settings.json` entry (`hooks/README.md`). `tests/test_gate_hook.py` checks each rule's label and lists the shapes it misses.

### Changed

- **`/pb-claude-global` v2.11.0.** The external action gate accepts one approval for a numbered list of exact commands, covering only what it names; merge, tag, release, publish, deploy and pushes to the default branch or with tag flags are never batched. Each approved item runs as its own Bash call. The gate hook is a speed bump on known Bash shapes, not a boundary. A commit is subject only; a body, if any, is at most 2 short lines.
- **`/pb-forge` v1.5.1.** External Actions Stop Hard points to the global gate instead of restating it and waits for the approval that gate requires: a feature-branch push and its PR may now share one numbered approval; merge and release stay separate.
- **`/pb-claude-project` v1.4.2.** When the project CLAUDE.md is untracked, the regeneration backup is its only history: it is copied to `~/.claude/backups/<project>/`, named to the second so a later regeneration does not overwrite it, and kept.
- **`/pb-pause` v1.9.5.** Step 6 points to `/pb-claude-project` for regenerate-then-diff instead of restating it.
- **`/pb-cycle` v1.2.1.** The commit body ceiling reads "at most 2 short lines", matching the global Register.
- **`/pb-claude-orchestration` v1.5.1.** In a long or failure-prone run, each pass writes its result to disk and returns the path, so a crash, refusal or API error loses one item, not the run.

## [v2.30.0] - 2026-11-03

`/pb-forge`'s Self-gate becomes a review ritual: finders report without editing, a lead vets every finding, fixes are re-reviewed on their own, and signoff checks the rulings landed.

**After upgrading:** `git pull` is enough; no command or skill was added, renamed or removed. Regenerate `~/.claude/CLAUDE.md` with `/pb-claude-global` to pick up the release-title rule. A forge progress file from an earlier version records Self-gate sub-stages by number; forge runs the full chain for it.

### Added

- **`/pb-review` v2.8.0: `--report-only`.** Reports every finding, including fixes it would otherwise apply, and changes nothing: no prompts, no remembered preferences, criticals listed first. The validation recheck still drops false positives. A caller can vet the findings before any edit.
- **Versioning** (`docs/command-versioning.md`): a command whose body changed since the last release must ship under a new version. A test checks every command against the last tag, working tree included, and the convention tests read front matter with a YAML parser.

### Changed

- **`/pb-forge` v1.5.0.**
  - **Self-gate:** findings from self-review, `/code-review`, handcraft and preflight, all run report-only, go to a lead, who rules take, reject or defer. The lead convenes a panel only for disputed or cross-lane findings, and you confirm. Fixes start from a clean tree, must pass the tests, and get an independent pass scoped to the fixes. The loop stops when a vet takes nothing, or after two rounds with a proposed guard. Preflight runs again on the final tree before signoff. `/code-review` runs, rather than being offered, when the arc ends in a release, and also triggers on docs that record rulings, decisions or quotations. Sub-stages are named.
  - **Leg boundaries:** at Plan→Execute, forge writes everything the next stage needs into its progress file, says the context can be compacted (or the session ended), and stops. The Execute hand-off says the same for when execute is done.
  - **Finished arcs:** the progress file moves to `todos/done/forge-<slug>.md` instead of being deleted, since delete commands are commonly denied. A taken name gets a date-and-time suffix, and an archive is never overwritten.
- **`/pb-resume` v1.11.0.** Proposes archiving a finished forge progress file by forge's rule, not deleting it.
- **`/pb-huddle` v1.7.0.** Checks whether work already exists by its thesis, not a keyword grep, and a fact-check must name an instrument that can answer the claim. It also vets disputed review findings at a `/pb-forge` Self-gate.
- **`/pb-claude-global` v2.10.0.** The GitHub Artifact Register covers releases: a `vX.Y.Z - <pet name>` title (`vX.Y.Z` when unnamed), upgrader-facing notes, no generated PR list, and the same attribution strip as other artifacts.

## [v2.29.0] - 2026-10-03

`uninstall.sh` no longer removes same-named symlinks in `~/.claude/commands/` that point outside this repo.

**After upgrading:** `git pull` is enough; installs are symlinks into the clone, and no command or skill was added, renamed or removed. If your `.claude/CLAUDE.md` came from `/pb-claude-project` and your working context is not `todos/1-working-context.md`, regenerate it. If you ran `uninstall.sh` before this release and keep your own `pb-*` links in `~/.claude/commands/`, check they still exist.

### Added

- **`/pb-todo-implement` v1.3.0: approved-plan mode.** For a plan the owner already approved, one explicit "y" covers every approval stop up to the commit, for one todo. The commit stop shows the whole staged diff (`git diff --cached`); deviations, failed validation, manual verification and the next todo still stop.
- **`/pb-forge` v1.4.0 and `/pb-resume` v1.10.0: forge cleans up its progress file.** Once the work merges, or releases if it ships one, forge marks `todos/forge/<slug>.md` as `SHIPPED` and deletes it; if the delete is denied, resume lists the file and offers to remove it. With no remote, forge skips the PR step.

### Changed

- **`/pb-huddle` v1.6.0.** Looks things up before convening (the current plan, a one-command measurement), and skips the huddle when a check in the repo already fails the proposal. Every fact in the brief names its check or is labelled unverified; unchecked claims are fact-checked before the lead responds (`/pb-clara-curator` v1.0.1). In-session overrides go in the brief, deviations from an agreed list are stated before acting, and a follow-up re-huddle messages the same agents.
- **`/pb-plan` v2.2.0.** A requested huddle runs on the decision forks before the prompt. Forks the user has not answered stay `decisions pending` and never reach `/pb-spec`.
- **`/pb-preflight` v1.1.1.** For a static site, check 4.3 fetches every file of the deployed build from its public URL and requires a byte-for-byte match, against the deployed build or a rebuild with its pinned toolchain; host control files such as `.nojekyll` are not served. A host, zone or proxy change you made means re-verifying what the provider handles for you.
- **`/pb-spec` v1.2.1.** Verifies a no-behaviour-change claim by diffing the produced output, not by re-reading the code.
- **`/pb-commit` v2.3.1.** Gates the commit on the proving command's exit code, not a pipe's: `test | tail && git commit` gates on `tail`.
- **`/pb-handoff` v1.1.1.** Leaves a handoff alone once the receiver has started on it; one nobody has opened can be extended.
- **`/pb-repo-readme` v1.1.0.** Has the README state every design-doc limitation that would change an adoption decision.
- **Versioning** (`docs/command-versioning.md`): a command bumps its version once per release; later changes amend the unreleased notes. A test enforces it.

### Fixed

- **`uninstall.sh` removed any symlink named like a playbook command**, including same-named links pointing outside this repo. It now removes only links that resolve into this repo's `commands/`, including through a symlinked repo path or into a renamed category, and `install.sh`'s orphan prune uses the same test. Links it leaves in place are reported as skipped.
- **`/pb-pause` v1.9.4 and `/pb-resume` find the working context by glob** (`todos/*working-context*.md`), so a project using `working-context.md` no longer fails the health check. Pause also checks tracker items against the code before trimming them.
- **`/pb-claude-project` v1.4.1:** the template pointed at `todos/1-working-context.md` while telling the generator to link the glob.

## [v2.28.0] - 2026-09-24

The Q3 2026 evolve: the auto-loaded CLAUDE.md files stop re-teaching the model and record only what it cannot derive, and whether the playbook helps or constrains the model becomes a standing question every cycle. Also a `/pb-preflight` rewrite and a tooling cleanup.

**After upgrading:** re-run `scripts/install.sh`, which now removes command and skill links whose source is gone. Regenerate `~/.claude/CLAUDE.md` with `/pb-claude-global` and `.claude/CLAUDE.md` with `/pb-claude-project`: both templates changed, and generated files do not update through the command symlinks.

### Breaking

- **`/pb-preflight` v1.1.0: `N/A` is no longer a writable outcome.** A bullet outside your surface is not rendered at all; the rest resolve to PASS, FAIL or DELEGATED (provider, verified date). Bullets are renumbered `N.M`.
- **Regenerated CLAUDE.md files lose sections.** Global drops Development Ritual, Session Ritual and the Model Selection paragraph (`/pb-claude-global` v2.9.0). Project drops Testing, Environment, Session Quick Start and all per-commit state (`/pb-claude-project` v1.4.0). Hand-written content under `## Custom (Manual)` is carried across.

### Added

- **`/pb-evolve` v1.4.0: help-or-constrain, every cycle (Step 3.5).** Does each surface still structure and check the model's work, or hold a stronger model back? Facts come from fetched vendor docs, not recall. The review is two-sided: name where the model needs more structure before proposing a cut. A rule is deleted on documentation or observed sessions, never on the model's account of its own defaults. It edits what commands say; retiring a command stays a human decision.
- **`/pb-preflight` v1.1.0: surface assessment.** Step 0 picks a profile (Service or Static/Managed) or declares and justifies another, so the gate shows only the bullets that apply. DELEGATED names who owns a concern you do not operate, and when you last checked.
- **The metadata pipeline runs in CI**, with two invariants: extraction covers every command, and the validator rejects a malformed record. It runs non-`--strict` because the extractor still reads fenced sample blocks as command references.
- **`TestTemplateCurrency`**: no model version strings in either CLAUDE.md generator template. Tests 115 → 121.

### Changed

- **`/pb-claude-global` v2.9.0.** Verification stays as done-criteria ("done is shown, not asserted") and goes as instruction: current Opus verifies its own work, and telling it to verify again costs tokens without adding quality. "Confirm multi-file changes before acting" becomes a scope rule. The paragraph naming a model version is deleted, not refreshed. The generator gains Step 0, so Custom (Manual) blocks survive regeneration, which the template had promised without a mechanism.
- **`/pb-claude-project` v1.4.0.** The generated file records only what a reader would not find in the repo in one pass: commands that work, generated paths, guardrails, conventions. Per-commit state is banned and the working context is linked instead. The template no longer asks for the status line its own rules forbid. `/pb-greenfield` v2.0.1 follows.
- **One CLAUDE.md size figure: under 200 lines**, Anthropic's published target, for both files. Token budgets, summed totals and BEACON-heading counts are gone; the prefix is a reader's marker with no mechanical effect. `/pb-context-review` v2.3.0, `/pb-pause` v1.9.3, `/pb-resume` v1.9.2.
- **`/pb-claude-orchestration` v1.5.0.** Delegation is capped: large, genuinely independent tracks only, and never a subagent to check your own work. Harness facts are dated instead of named after a model.
- **`/pb-forge` v1.3.0.** Self-gate sub-stage 2 is offered, not run. The assistant can now start `/code-review` itself, and an automatic extra self-check on every diff over the trigger is over-verification. Forge and `/pb-ship` v1.2.1 now link `/pb-preflight` both ways.
- **`/pb-huddle` v1.5.0.** Briefs, sketches and summaries are claims about the work: open what they rest on before briefing the panel.
- **`/pb-pause` v1.9.3.** The recap stays in the pause notes and `/pb-resume` archives it. Archiving at pause made resume skip the review the archive exists for.
- **FAQ** states the breaking-change policy the project follows: recorded per command in `breaking_changes`, listed under Breaking, in any release.

### Removed

- **The voice-block convention**, at 3 of 118 commands after seven months. `/pb-start` v2.3.1 drops its block; `/pb-review` v2.7.1 keeps the output decision as a plain line.
- **Four superseded metadata scripts** (720 lines) and two import symlinks. One script-loading mechanism remains.

### Fixed

- **`install.sh` left a dead link behind whenever a command was renamed or retired.** It now prunes links into the repo whose source is gone.
- **The metadata validator rejected all 7 `commands/utilities/` commands.** `VALID_CATEGORIES` is the single source, pinned to the directory listing by a test.
- **`book/llms.txt` listed 114 commands.**

## [v2.27.0] - 2026-08-03

### Added

- **`/pb-review-incoming` v1.2.0: a third mode, for the consumer side of a release.** Four directions exist between a project and a sibling library; the command owned three, and *a consumer adapting to a release that was just cut* was covered nowhere. That work is not a version bump: read the changelog, diff what you actually consume, decide, migrate config, re-pin, update contract checks. **Release mode** resolves scope to a version delta paired with the consumed surface, inherits the empty-resolution hard stop (*"already on that version"* is an answer, not a clean intake), and states that **what you consume and what was published may differ** -- a SHA pin, a fork, a vendored patch, a pre-release, a registry artifact disagreeing with its own tag. Step 5 gains **adopt / pin / skip** per unit of the delta, the per-commit table now scoped explicitly to range mode, and a **required digest**: concerns surviving adoption is mandatory with no empty case, because it exists in no other artifact and evaporates once a green intake feels finished; highlights and adjustments are required when non-empty, since forcing a line into an empty section teaches filler. Step 3 gains a mandatory release-notes-versus-code check on the mechanism already used for the register -- extract, compare, cite -- because a release note can be wrong in a way your tests cannot catch, having encoded what you believed the note said. Two corrections the requesting handoff did not have. **The security signal list already contained *new or bumped third-party dependencies***, the entire subject matter of a release intake, so it fired on every run; a rule that always fires carries no information and discredits its neighbours, and release mode now narrows it to transitive-dependency changes, new egress, new subprocess or build hooks, changed parsing of untrusted input, and maintainer or signing changes. **And the founding asymmetry does not transfer:** a published artifact carries its own contract, so *trust the content* -- which is derived from that asymmetry -- is not a licence here. Every forking step answers all three modes. `/pb-learn` v1.1.0 lands in the same commit, since separately is how a cross-reference becomes never: a session looking for dependency intake reached for it and guessed wrong, so its When-NOT-to-Use names the right door. **The claim is scoped** -- demand evidence from one project that did the work by hand, not evidence the shape works.
- **A third convention guard, installed by the second `/pb-review-incoming` run (113 → 114 tests).** The ≤5 Related Commands ceiling was enforced on the `## Related Commands` body section and never on the `related_commands:` front-matter field — by the test and the validator alike — so a command could carry seven and pass every gate. `/pb-standards` did, reaching 7 while CI stayed green. The count now applies to both lists. Two sibling rules were measured and deliberately **not** installed: front-matter/body set divergence (16 of 118 commands, and never a declared rule) and the register's 0-2 line commit-body ceiling (8 of the 39 commits since v2.26.0 exceed it). A guard for either would ship with a baseline larger than the debt it caught, which makes both a question for `/pb-evolve` rather than a check.
- **`/pb-review-incoming` (117 → 118 commands): ratify changes authored in another project's session.** A change written by a session deep in a *different* repo arrives with an asymmetry nothing in the review family handled: the author had evidence you cannot reconstruct -- the failing build, the run that hung for 1509 seconds -- and did not have your conventions loaded. `/pb-review-code` assumes the opposite, that the author is reachable and will address findings; half its body is receiving feedback and resolving disagreement, and there is nobody there. So this command inverts the weighting (**trust the content, scrutinize the conformance**) and resolves every verdict into an action on your own history -- take, fix-then-take, or revert -- one per commit rather than one per batch. Policy is read from the *receiving* project, never from the command: if the project declares no relevant convention, the command stops and says so, because a gate that invents rules manufactures findings the author had no way to anticipate. It closes with the step that gives it a decay curve -- every conformance item checked by hand that a machine could check gets installed as a check before the push, so the second batch is cheaper to ratify than the first. Step 0 covers the producing side: conform before you commit into a repo you are a guest in, and let the paperwork ride in the same commit as the change. `/pb-review-code` v2.3.0 forks its family decision tree on author reachability; `/pb-resume` v1.7.0 routes an unratified batch here at Step 3, which is where one surfaces.
- **`/pb-review-incoming` v1.1.0: scope resolves from any input, and push state is not ratification state.** v1.0.0 scoped the batch with `origin/main..HEAD`, which answers *what has not been pushed* -- a fact about the remote. Work already synced is exactly as unratified as work that is not, so on the most common case the scope resolved to **empty** and the command walked every remaining step, found nothing, and reported a clean intake. That is the defect `/pb-llm-guidelines` v1.2.0 describes -- silence and health indistinguishable -- reproduced inside the command that ratified it four days earlier. Scope now normalizes any input (last N commits, since a SHA or tag, since a branch, a patch, the working tree) into a range or a worktree, prints what it resolved to, and **hard-stops on an empty resolution**. Worktree scope became a distinct mode: with no commits there is no message register to check and nothing to revert, so it outputs a **commit plan** -- how to split the work so each change carries its own paperwork -- and verdicts come on the second pass. Three guardrails followed: the register check gained a mechanism (quote it from where the project declares it, extract the messages, compare, cite the violating text) instead of asserting conformance in a table cell; trust-the-content now stops at a declared list of security signals, since incoming code is untrusted input and the asymmetry justifying trust says nothing about a careless change; and REVERT checks `git branch -r --contains` first, because a revert on published history is itself a published change.
- **Two convention guards, installed by the first `/pb-review-incoming` run (108 → 111 tests).** A command whose *body and version* both changed must bump `last_reviewed` in the same commit, and a commit that bumps any command's version must carry its CHANGELOG line. Both defects were invisible to the existing 108 tests and a passing validator. The first rule is deliberately narrower than "edited files need a review date": 83 of 118 commands fail that, mostly from bulk passes where the review date is *correctly* untouched, since a mechanical version-set is not a review. Restricting it to substantive edits cuts 47 historical hits to 11. The remaining 8 pre-existing entries are recorded in `REVIEW_DATE_BASELINE` and 4 split-paperwork commits in `GRANDFATHERED` -- both are debt that may only shrink, with a second test failing if an entry is fixed but left behind, so neither list can quietly become an exemption list.
- **Three new personas complete the team (114 → 117 commands).** `/pb-elena-design` (Elena Rossi): design craft across usability, visual hierarchy, and design-system/brand, modeled on Norman, Rams, and Zhuo. `/pb-travis-security` (Travis Ormandy): the adversarial security voice, attacker's mind and trust boundaries, PoC-driven, modeled on the Project Zero researcher. `/pb-clara-curator` (Clara Ellis): curator and huddle orchestrator, owning coherence, the complexity budget, and lifecycle, and holding the synthesis seat of `/pb-huddle`.

### Changed

- **Two defects in the convention guards, found reviewing the release changeset (114 → 115 tests).** `get_related_commands_count` did not skip fenced blocks, so a generator command embedding a *sample* `## Related Commands` block had the sample counted first, the scan ended at the fence, and the function returned 0 -- which `test_related_commands_within_limits` reads as "no section" and skips. `/pb-new-playbook` left the ceiling check silently that way: **the test counted 0 where the validator counted 4**, because `validate-conventions.py` had handled fences since it was written and the test never did. One rule, two implementations, and the blind one is the one guarding CI. A regression test covers both orderings, including a fenced sample that appears *before* the real section. Separately, `last_substantive_version_bump` walks each command's history one `git show` at a time and is called across all 118 files by two different tests with no caching -- **537 subprocesses and ~10.5s per pass, run twice**. Both it and `commit_changed_body` are now `lru_cache`d, since git state cannot change mid-run: the second pass drops to 0 calls, and the suite goes from 34-100s to 26s.
- **`/pb-review-incoming` v1.2.1: a hard stop still owes the digest's concerns section.** Found by running the new release mode against this repo's own GitHub Actions surface an hour after writing it. The delta resolved empty -- every consumed action already at its latest published major -- so Step 1's hard stop fired correctly and skipped Step 5, **discarding three things the scope resolution had just learned**: that every pin is a floating major tag and therefore a moving pointer no delta can observe, that the surface carries one third-party action where the narrowed maintainer-and-signing signal actually bites, and that the project declares no pinning policy so that check is out of scope rather than failed. Both rules read correctly in isolation. Only running them together showed that *an empty delta ends the run* was silently ending the digest with it -- which is the failure the digest exists to prevent, one step earlier than the digest is written. An empty delta is a **finished** intake, not an aborted one; highlights and what-was-adjusted stay correctly empty there, concerns does not. Review would not have caught this, and the run that found it is now its regression test.
- **`/pb-resume` v1.9.0: standard mode ends in a proposal, not a change.** v1.5.0 gave Step 0 a SURFACE→ACT→ARCHIVE shape because recaps were being archived without ever changing anything -- a write-only log. The fix worked and overshot: `0b` said *"Obvious fix → apply it. **Commit**"* and the summary line declared the default to be *"act, then report,"* promising that *"the user can override any action before archiving"* -- **an override the same section forecloses**, since the commit exists before the report renders. A resume run then found five unpushed commits and a red baseline and began fixing them, spending context the person who paused already had: what the batch was for, and what they had decided to do with it. The acting is kept and the consent moves earlier. `0b` becomes CLASSIFY, sorting findings without executing them; new terminal **Step 5** consolidates everything Steps 0-4 surfaced into one proposal and stops; Step 3's `/pb-review-incoming` routing demotes from a mid-step imperative to detection that feeds it. The act/propose test is a property of the *action* -- **could the user undo this without knowing it happened?** -- not of whether the file is gitignored: a commit is trivially reversible and completely invisible, which is the combination that costs an afternoon. The recap archive stays automatic, being the command's declared job and announced in the same breath. **Deep mode is unchanged and ungated** -- typing `/pb-resume deep` *is* the authorization to regenerate and verify, so it acts without asking twice. One rule lands wider than resume and is marked as such: findings from investigation the command did not prescribe are proposals, never actions -- going looking is cheap and often right, acting on what you find is what needed permission. `## Quick Commands` deleted, 6 of 6 rows duplicating Steps 1-3. Deep-mode steps renumber 5-6 → 6-7.
- **`/pb-pause` v1.9.0: the commit is automatic, the push is not.** Step 1 ran `git push origin $(git branch --show-current)` with no gate, against the global rule that says stop before any externally-visible action and wait for an explicit go in a new message. Committing needs no further permission -- preserving work state is what the command was invoked for. Publishing is a separate decision with a different blast radius, and pause is the command that runs when the user is least able to catch a bad one: end of session, on whatever branch happens to be checked out, which is sometimes `main`. The step now prints what would publish and waits. If the go does not come, the work is committed locally and unpushed, which is **a complete pause rather than a failed one** -- stated so the next session does not read the missing push as unfinished business.
- **`/pb-standards` v1.3.0: sections IV and VIII trimmed to what only this file carries.** IV restated Go, Python and frontend rules that `/pb-guide-go`, `/pb-guide-python` and `/pb-patterns-frontend` own and go deeper on -- a detail doc restating its own summary has the relationship inverted -- so it now points at them and keeps only Node's three load-bearing rules, Node being the one stack with no dedicated guide yet. VIII shed a duplicated non-negotiables list, an ASCII cycle diagram, a Make-specific gate block and a quick-reference table that `/pb-cycle` and the Non-Negotiables BEACON already carry, keeping only the quality-gate rule that is nowhere else. 303 -> 257 lines.
- **`/pb-standards` v1.2.0 and `/pb-claude-global` v2.7.0: a Register section, and two defects reading for it exposed.** Nothing in the corpus governed *how* authored output reads, so the same guidance was restated by hand each session and the GitHub Artifact Register sat in the global template as an orphan -- a rule about commits and PRs with no parent idea to specialize. The Register names three properties in priority order: **minimal sufficient** (sufficiency is the floor, minimality the ceiling, and the order matters -- omitting a load-bearing constraint is not minimal, it is wrong; cutting a passenger word is), **humble-best** (do the best work you can without performing it), and **peer-to-peer** (the reader is a competent colleague short on time). It covers code as much as prose, since register in code is naming, function length and structure -- a codebase that reads like it is showing off fails the standard exactly as a comment that does. It defers to a project's own register where one exists, and it carries a falsifiable test rather than an admirable one: delete a line and ask whether a competent reader now decides worse; if not, it was a passenger. Reading `/pb-standards` end to end for this surfaced two defects it had been shipping since February: a `[Country]` placeholder presented as a standard (*"the primary userbase is [Country]-centric"*), now a rule to name the userbase and ecosystem explicitly, since unstated assumptions about the user are the ones that survive longest unchallenged; and a docs rule with no verb and no terminal punctuation that could not be parsed as an instruction.
- **`/pb-claude-global` v2.6.0: comments carry constraints, not rationale.** An invariant, a gotcha, or why the obvious approach fails belongs in a comment; a decision or a justification belongs in the commit message or the decision doc, which already holds it. Added to the Code Quality BEACON with a generation-checklist entry. The session that motivated it cut 67 comment lines to 29 across four files with no loss of meaning.
- **`/pb-resume` v1.8.0 and `/pb-pause` v1.8.0: the recap archive is the project's archive, not a path this repo picks.** v1.6.0 moved the archive to `todos/done/lessons.md` because `memory/` in a *consumer* project read as a tracked directory holding session narrative. In a Claude Code project it is not: `memory/` is the auto-memory directory outside the repo, nothing is tracked, and it is auto-loaded into context each session -- so the move traded recall for tidiness against a premise that did not hold there. v1.6.1 then tried to close the gap by keeping the old archive and pointing the new one at it, which **creates the fork it cites as the hazard**: new entries land in one file while the history sits in another, and *"splitting a log without saying so is how months of recaps quietly fork"* describes the remedy as accurately as the disease. It also left `/pb-resume` reading one path at Step 0a and writing another at Step 0c, so a project mid-split could archive the same recap twice. Both commands now name one thing -- the archive is wherever this project's recaps already go, and a project without one starts at `todos/done/lessons.md`, which is the default *because* `todos/` is gitignored, stated so a project can check its own location against the property instead of matching a filename. An archive that genuinely violates it moves by a decision raised with the user, never a silent migration. The v1.6.1 pointer-file mechanism is deleted rather than amended. **`TestRecapArchiveCoherence` (111 → 113 tests)** guards both halves: the fork-and-point-back rule cannot return, and the pair cannot drift on the default. Three version bumps shipped this divergence past a passing suite, because every existing test checks metadata shape and none could see two steps of one command contradicting each other.

- **`/pb-repo-init` is now `/pb-greenfield` (v2.0.0) -- renamed and rewritten in place. The old name no longer resolves.** It was titled "Initialize Greenfield Project" but emitted a phase plan and executed nothing; 6 commands and 7 docs had been describing execution it never performed. It now takes a sentence and writes a repo: five shape questions, one routing decision (Gist topology hands to `/pb-zero-stack`, everything else continues), an ecosystem-native scaffold, and the playbook layer -- `git init`, `/pb-context`, then `/pb-claude-project` -- so `/pb-resume` works on day two. A closing step routes to `/pb-design-language`, `/pb-repo-about`, and `/pb-voice` only when the shape it just established makes them apply; it does not define voice or positioning, which are discovered by building. The plan-emitting content it shed lives in `/pb-plan` -> `/pb-spec`; directory trees belong to the ecosystem initializers. Callers, docs, and the `SUMMARY.md` nav label follow the rename. Command count unchanged at 117.
- **Persona sharpening: a Boundary & Authority block on every persona.** The six existing personas (Linus, Maya, Alex, Jordan, Kai, Sam) each gained a `## Boundary & Authority` section: the lane they own, the concerns they route to a sibling, a "don't confuse me with" line for the collision pair, and their domain authority. Legacy `*Created: … | vX.Y.Z*` footers dropped in the same pass. Minor version bump each.
- **`/pb-huddle` v1.2.0: four-role model and the nine-persona roster.** Explicit roles replace the flat "no persona dominates" rule: Claude (process orchestrator), Clara (curatorial orchestrator and synthesis seat), a topic-selected Lead who frames and closes in-lane without anchoring the parallel challenge round, and the Panel. The selection guide gains a Lead column, the roster registers all nine personas, and a test guards it against drift. The old egalitarian rule becomes equal voice plus weighted in-lane authority.
- **`/pb-new-playbook` v2.1.0: encode this cycle's authoring guards.** Step 4 teaches dash discipline (single hyphen default, `--` earned) and points at `/pb-handcraft` as the last pass before shipping, framed by the shapes-over-words meta-principle so the banned-phrase list reads as corroborating signal, not a blocklist that rots. Integration Validation gains a changelog-as-it-lands check and a command-count-bump check.
- **Planning-command output moves under `todos/` (`/pb-sketch` v1.1.0, `/pb-spec` v1.2.0, `/pb-plan` v2.1.0, `/pb-todo-implement` v1.2.1).** Sketch and Path-A spec output moved from git-visible `sketch/`/`plan/` at repo root to `todos/sketch/` and `todos/plan/`, the working-material root -- consistent with Path B's `todos/releases/`. Dogfooding these commands on the playbook no longer leaks planning artifacts into the repo. Existing `sketch/{name}.md` and `plan/{name}.md` files keep working; new invocations write under `todos/`.
- **`/pb-claude-project` v1.1.0: single Guardrails section, BEACON-marker alignment.** The generated structure prescribed two overlapping guardrails sections (one nesting a code fence); collapsed to a single `## BEACON: Project Guardrails`. Added a BEACON-alignment note so generated project files prefix load-bearing sections with `BEACON:`, matching global CLAUDE.md and the live project file.
- **`/pb-pause` v1.5.1: deep-mode Step 6 no longer prescribes a blind regen.** Step 6 said to run `/pb-claude-project` outright, which overwrites a hand-evolved project CLAUDE.md. It now says to diff the generated output against the live file first and apply targeted edits when the live file carries content the generator won't reproduce.
- **`/pb-forge` v1.2.0: the slice escape.** The front arc produces text about work -- nothing in it can fail, so it can iterate indefinitely and feel productive throughout. The cursor now carries a front-arc tally: forge asks at two what this round will find that the last did not, and stops at three to propose the smallest slice that runs against real inputs. Alongside it, the rule the front arc was missing: **every acceptance gate states its falsifier before its first run.** A gate phrased as an open question ("could a reader who has never seen this implement it?") has no failing condition and therefore no passing one; it returns the same verdict for as many rounds as it is run, and each one reads as a finding rather than as evidence the instrument is broken. Two Red Flags added: the climbing tally, and the twice-repeated verdict.
- **`/pb-pause` v1.6.0 and `/pb-resume` v1.6.0: session and lesson notes live under `todos/`.** The recap archive moves from `memory/lessons.md` to `todos/done/lessons.md`. `memory/` is this repo's own on-demand topic tree; naming it in two commands that run in *consumer* projects told them to create a tracked directory holding session narrative -- which is what `todos/` already is, and is gitignored for. pb-pause gains a Step 0 that creates `todos/done/` rather than assuming a first pause has somewhere to write; the gap surfaces only on a project's very first pause, which is when the breadcrumbs matter most. pb-resume's strip step now says remove the body and leave a pointer, not comment the text out in place. **v1.6.1** closes the gap the move opened: a project that already has a `memory/lessons.md` keeps it, and the new archive opens with a line pointing back at it. Migrating history to chase a path change is churn; splitting a log without saying so is how months of recaps quietly fork -- which happened once, on this repo, before the instruction existed.
- **`/pb-llm-guidelines` v1.1.0: verify the thing, not the signal that reports it.** "Loop until verified" assumes the verification result reaches you intact, and three times in one session it did not: a `docker build` piped through `tail` exited with `tail`'s status and was reported as running when it had failed one second in, and twice a `gh run watch` that lost its connection reported failure on a run that was green. Section 4 now says to check the underlying state independently when an outcome arrives as a notification rather than as an observation, and to carry the exit code through any wrapper you write, since a pipeline discards it silently.
- **`/pb-llm-guidelines` v1.2.0: a watch that matches only progress is silent on a stall.** v1.1.0 covered the signal that arrives wrong; this covers the signal that never arrives. A monitor keyed to `^  chunk` and a completion line said nothing while a paid GPU run hung for 1509 seconds -- and nothing is also what a healthy quiet run produces, so silence could not distinguish the two. Section 4 now says to match the failure signatures as well as the progress ones, or to give the watch a deadline.
- **`/pb-llm-guidelines` v1.3.0: a deliberate mutation is cleanup you have not done yet.** Section 3 governs residue from changes you meant to keep and said nothing about changes you never meant to keep at all. A mutation harness -- source edited to prove a test can fail, a guard disabled to force a branch -- inverts the usual risk, because the restore runs *last* and is therefore precisely what a timeout, a `Ctrl-C`, or a raised exception kills. A 10-minute cap killed one mid-experiment and left a **disabled production guard** in a working tree another session was committing from; the mutation was intentional and reviewed, and what caught it was a `git status` run for an unrelated reason. Both halves of the rule are needed and the second is load-bearing: put the restore in a `finally` or outside whatever bounds the experiment, then confirm the tree with `git diff --stat` rather than trusting the harness's own cleanup -- a harness that reports having restored is reporting on the step that did not run.
- **`/pb-huddle` v1.3.0: bring a proposal to break, not a blank page.** The panel is sharpest adversarially against something concrete and weakest generating options from nothing. Step 1 now asks for a candidate answer -- write the worst defensible one if you have none, since being wrong in a specific direction gives every lens something to push on. Matching anti-pattern row added.
- **`/pb-huddle` v1.4.0: a standing deletion question, whoever leads.** Across two huddles the most valuable question asked was *what should be deleted rather than maintained* -- it retired a superseded renderer that would otherwise have been maintained indefinitely -- and it arrived only because Clara led one of them. Clara holds that lens but synthesizes rather than argues, so on a technical or infrastructure huddle it never enters the room, and a panel asked only what to build answers only what to build. It is now a standing line in every brief and a fourth bullet in Step 4's tensions, alongside the note that a deletion is a decision worth recording or it returns as new work next quarter.
- **`/pb-handoff` v1.1.0 and `/pb-pause` v1.7.0: run the handoff from the receiver's directory.** pb-handoff already required that *"file paths must make sense from the target project"* -- a rule with no mechanism, and the producing repo is the one place where every instruction in the document resolves. It supplies the working directory, the installed package, the environment file and the scratch paths the instructions assume, so an unrunnable command and a correct one are indistinguishable from there. Two handoffs verified this way were still carrying blockers that cost their receiver the first five minutes: a `python3 -m <pkg>` invocation that only resolves inside the source tree, and a credential named in neither document. pb-handoff gains **Step 6** -- `cd` to where the receiver will stand, execute the opening moves, fix, re-run -- and a seventh design principle: written here, run there. pb-pause's deep mode gains **Step 7** pointing at it, since writing the document is what a pause already does and verifying it is what it did not.
- **`/pb-review-hygiene` v2.2.0: before deleting a guard, ask what the guard in front of it assumes.** A cleanup pass had a strip-unused-code checkbox and no way to tell a backstop from an orphan -- and a backstop is unreachable in every test you have *by design*, since the primary guard fires first, which makes it indistinguishable from dead code by coverage, by grep and by reading. A real guard sat on a delete list for three review rounds on the reasoning "the guard in front fires first"; that guard compared each item to its cohort's own **median**, which moves with the damage under correlated failure, leaving the absolute ceiling as the only thing standing. New **Step 1.2a** replaces *does it fire?* with *what does the primary guard assume, and what happens here when that assumption breaks?*, with a table of the recurring shapes (cohort-relative comparisons, transient-error classification, boundary validation) and the note that relative guards and freshness windows share one failure mode: the reference moves with the damage. Two rules follow -- a candidate proposed and kept twice is evidence owed a recorded reason, not indecision; and delete the assumption, not the backstop.
- **`/pb-claude-orchestration` v1.4.0: Size the Pass, Not the Agent.** The subagent that must read a whole repo before it can answer is the one that dies mid-run on an API error, and it is the expensive one to lose because it dies late. Inline the evidence you already have, narrow the question, and prefer several lean passes to one heavy pass that reconstructs context from disk. Broad exploratory delegation is for when you genuinely do not know where to look; once you know, delegate the judgment, not the search.

- **`/pb-storage` v2.0.0: tiers re-cut on time to recover. The old tier names no longer exist.** `SAFE` / `MODERATE` / `AGGRESSIVE` described how a deletion *feels*; the replacements -- **SECONDS**, **A BUILD**, **A DOWNLOAD**, **NEVER** -- describe what getting the thing back actually costs, which is the question you are answering at 2am with a full disk. The audit below fixed five mislabelled rows *within* the old scale, but three of them only fit after a paragraph of apology: `~/.Trash` ended up under "MODERATE (Rebuilds on next use)" and rebuilds into nothing. That was the scale failing, not the rows. The new cut also expresses something the old one structurally could not: **Tier 3 needs a network.** Clearing a download-tier cache on Tuesday costs a coffee; clearing it an hour before a flight costs the afternoon, and the command now asks about connectivity before offering it. Tier 2 (Xcode DerivedData -- often the largest single reclaim on a Mac) is offline-safe and costs one compile, which the old scale buried alongside SDK deletion. **Tier 4 is not a tier you run:** `~/.cache`, `~/.Trash`, docker named volumes, Xcode Archives, Safari LocalStorage and AVD state are absent from every sweep including the everything block, because no flag can make a per-item decision. `## What This Does NOT Clean` narrows to user data proper (`~/Documents`, `.env`, git repos) and points at Tier 4 rather than duplicating it. Tier names are a public surface, so this is a major bump with a recorded breaking change.
- **`/pb-storage` v1.2.0: dry run first, and the tier audit `~/.cache` earned.** v1.1.0 moved one mislabelled row; this applies its test to every row -- *can this be deleted without a human deciding anything?* **Five more failed.** `~/.Trash` was in Tier 1 as *"already deleted items"*, which is the same reasoning that nearly destroyed a model file: those files are there because someone chose to put them there and has not confirmed deletion. `~/Library/Safari/LocalStorage` was listed as a cache the *"browser regenerates"*; it is site data -- drafts, offline state, signed-in sessions -- and it regenerates into nothing (Safari's actual cache is `~/Library/Caches/com.apple.Safari`). `docker system prune -a --volumes` sat in Tier 3 alongside "must recreate emulators", but named volumes are databases: not reconfiguration, data loss, and `--volumes` is now opt-in after `docker volume ls`. `~/Library/Developer/Xcode/Archives` carries the dSYMs that symbolicate crash reports from shipped releases, so it is no longer swept. `~/.pub-cache` gains the caveat that it holds `dart pub global activate` executables. Structurally, Tier 1's `~/Library/Caches/*` glob already deletes the `pip` and `CocoaPods` rows listed under Tier 2, which is now documented rather than surprising. Alongside the audit, **every tier leads with a dry run** -- the same `find` with `echo` in place of `rm -rf` -- and expert mode is framed as that substitution rather than as a faster way to skip it. "Nuclear" now explicitly means accepting re-downloads, never destroying data, so it still excludes all four unrecoverable paths.
- **`/pb-claude-project` v1.2.0: wire the preservation contract that was only ever described.** The command told you to mark hand-written sections `## Custom (Manual)` with *"[Preserved on regeneration]"* -- but the generated structure it emits contained no such section, and no analysis step ever read the file it was about to overwrite (Step 6 checked README, CONTRIBUTING and `docs/`; the existing CLAUDE.md got a `cp` backup and nothing more). A contract stated in one place and wired in none, which is why regenerating felt dangerous and hand-editing became the habit. Now: **Step 0** reads the file being replaced, inventories its `## Custom (Manual)` blocks, and resolves any hand-written content found *outside* the marker down one of three routes -- derivable (let generation own it), tribal (move it under the marker), or reference material (move it to `docs/`). The generated structure carries the section, the backup instruction became backup-*and-diff* since a backup nobody compares is theatre, and two checklist items verify the blocks survived verbatim. **`/pb-pause` v1.6.2** drops the v1.5.1 caveat that routed around the generator for hand-evolved files: regenerate-then-diff is the path, and content that vanishes is a signal to file it under the marker, not to hand-edit forever.
- **`docs/glossary.md` becomes Playbook Vocabulary -- 264 lines to 15 terms, with a guard.** Three stale rows were corrected in this same cycle (below); the rewrite removes the mechanism that produced them. Gone: the 23-row Command Reference table restating command titles and purposes, and the general software-engineering definitions -- *branch*, *refactor*, *circuit breaker*, the abbreviation table -- each a copy of something defined better elsewhere and maintained here by nobody. What remains is the vocabulary this playbook actually coins and a reader keeps meeting without a definition: BEACON, Resource Hint, Persona, Boundary & Authority, Lane, MLP, Shadow Path, Scope Mode, Definition of Done, Session Recap, and the rest. Terms local to a single command (`arc cursor`, `front arc`, `falsifier`) were deliberately **not** promoted -- measured across the corpus they appear in one file each, and centralizing them would recreate the second-copy problem rather than solve it. The page now states its own rule -- *every claim is either definitionally stable or machine-checked, nothing in between* -- and `tests/test_glossary_conventions.py` enforces the checkable half: command names in prose must resolve to real commands (the gap `check-links.py` structurally cannot see, since it validates hrefs and these were bare mentions), and titles, counts, and version strings are rejected outright. Nav label follows the H1.

### Fixed

- **`/pb-storage` v1.1.0 and `/pb-doctor` v1.1.0: the disk check measured a volume that never moves, and the "safe" tier could destroy a model file.** Three defects, all found by running the commands for real on a macOS dev machine rather than reading them. **(1)** Both commands ran `df -h /`, but on APFS `/` is the read-only signed *system* volume and its capacity percentage is effectively constant — measured live, `df -h /` reported **24%** while `/System/Volumes/Data`, which holds everything, was at **84%**. The documented "run when disk exceeds 80%" trigger could not fire. Both now measure the Data volume, with a note that `Avail` is shared between the two while `Used` and `Capacity` are not. **(2)** Tier 1 — *"SAFE (Always reversible, no side effects)"* — listed `~/.cache/*` and shipped a blanket `rm -rf` over it. `~/.cache` is a convention, not a guarantee: it holds downloaded model weights, provisioned VM images and vendored toolchains. On the machine in question it held a hand-downloaded speech model a project depended on for verification — deleting it would have broken that pipeline silently, and "the cache regenerates" is exactly why nobody would have looked there. A tier whose safety depends on a human judgement call is not a safe tier, and Tier 1 is the one wired into the crontab example, so `~/.cache` **moves to Tier 2** and is enumerated before deletion. The exclusion list is the reader's, produced by the enumerate step on their own machine; the command ships placeholders, because there is no correct default. It is absent from every unattended block, including the nuclear one. **(3)** `/pb-doctor` used GNU `ps aux --sort=` in five places, which macOS `ps` rejects outright — on a playbook whose own header says *"Platform: macOS"*. Replaced with BSD forms (`ps -Ao pcpu,pmem,comm -r`). Deletion moved off globs onto a single `find <dir> -mindepth 1 -maxdepth 1 -exec rm -rf {} +` idiom used everywhere: in zsh a glob matching nothing (an empty `~/.Trash`) aborts the whole `rm` before it touches any of its *other* arguments and exits 1 — which the `2>/dev/null` those lines carried turned into silence. Pointing `find` at the directory has no such failure; an empty directory is simply nothing to do. `~/.Trash` additionally needs Full Disk Access, which it never had and never documented — it now returns a named error and a fix instead of failing quietly.

- **`docs/glossary.md`: three command-reference rows named commands by titles they no longer have.** `/pb-review` was listed as "Comprehensive Review -- Multi-perspective code audit", which is `/pb-review-comprehensive`'s job, so the published site sent readers confidently to the wrong command; it is "Automated Quality Gate". `/pb-commit` and `/pb-start` had stale titles from earlier renames.
- **`mdbook/SUMMARY.md`: the `docs/voice.md` nav label promised a standard the file doesn't set.** "Voice Guide" reads as a prose style guide; the file documents how playbook commands talk to *you*. Relabelled "How Commands Talk". `/pb-voice` remains the prose gate, and the two are unrelated on purpose.

- **`validate-conventions.py`: fenced Related Commands templates no longer shadow the real section.** The Related Commands scan skips ``` fenced blocks, so generator commands like `/pb-new-playbook` (which embed sample sections in code fences) validate against their own section instead of a template placeholder. Adds a regression test.

## [v2.26.0] - 2026-07-13

### Added

- **skills/ infrastructure.** New `skills/` tree (sibling to `commands/`) for compound executable skills: a `SKILL.md` entry point plus `references/` and `workflows/`. Installed to `~/.claude/skills/` via `install.sh`. First skill: `pb-threat-hunt`.

### Changed

- **`/pb-forge` v1.1.0: review arc as a compound Self-gate chain.** Self-gate is now a compound verify stage (review → code-review → handcraft → huddle signoff → preflight); each sub-stage fires on concrete triggers and catches what the prior missed. The cursor tracks sub-stage progress for resumption; Peer simplifies to `/pb-pr`.
- **`/pb-threat-hunt` v1.1.0: deeper audit passes.** Pre-Hunt Sweeps gate the hunt (govulncheck, config drift, supply-chain); a 3-vote adversarial verify with diverse skeptic prompts replaces single-vote; CSP contextual audit; DNS-rebinding payload; a WebSocket/SSE search pass. Cross-references the executable skill.
- **`/pb-voice` v2.3.0: research-driven tell refresh.** Adds the shapes-over-words meta-principle (the vocabulary rotates every model generation, so the word lists are corroborating signal, not a blocklist; weight structural and syntactic tells over any single word). New tells: markup-leak artifacts (`contentReference`, `oaicite`, `turn0search`) in Cat 9, vague-authority attribution in Cat 8. Positive-craft tests wired into existing categories: name-the-dog + verifiable-detail-per-paragraph (Cat 8), earned-vs-named transition delete-test (Cat 5), 5-word-band burstiness test (Cat 7). Antithesis elevated to the strongest current syntactic tell (Cat 3).
- **`/pb-handcraft` v1.5.0: fires `/pb-voice` as a required lens.** The voice pass was conditional ("if configured") and Lens 2 kept a shallow duplicate of voice's prose-tell list. Now the voice pass runs on every prose-bearing artifact, and the duplicated prose/structure/typography blocks are removed; voice is the single source of truth for prose tells. Lens 2 keeps code/comment tells and gains code-specific ones (comments explain what-not-why, commit body re-narrates the diff, over-descriptive identifiers). Lens 6 defers register calibration to the voice pass. A `tests/` regression check guards the delegation from drifting back.
- **`/pb-handoff` v1.0.1, `/pb-claude-global` v2.4.1: dash-rule alignment.** Both still framed `--` as the em-dash substitute (`use -- instead`, `Uses -- not em dashes`). Aligned to voice v2.3.0 Cat 9: single hyphen is the default, `--` is earned, not a blanket stand-in.
- **Corpus-wide hygiene sweep (prose + dead references).** Two-lens pass (structural hygiene + `/pb-voice` v2.3.0 AI-tell detection) over 150 surfaces: 114 commands, the `pb-threat-hunt` skill, 23 docs pages, the book site, and README. Fixed stale counts (`107`/`17`→`114`/`18` design rules), dead references (`/pb-review-context`→`/pb-context-review`, dropped the non-existent `examples/` section), a stale install note (now installs `skills/`), and dash/prose tells (single hyphen default, `--` earned). Prose-level maintenance, no command version bumps. 79 files, net -23 lines. Legacy per-command version footers deleted (18 files, mostly drifted or placeholder); frontmatter `version` is the single source of truth. `/pb-new-playbook` no longer teaches the footer in its scaffold templates.

### Fixed

- **CHANGELOG version-link check.** `validate-conventions.py` now flags any `[vX.Y.Z]` header missing its footer link; backfilled footer links for the tagged v1.x releases (v1.1.0 and v2.14.1 have no tag, so remain intentionally unlinked); added the `pb-patterns-security` back-link.

## [v2.25.0] - 2026-07-02

### Added

- **Session Recap** — `/pb-pause` writes a thorough `### Session Recap` section in pause notes (assistant-driven reflection on lessons, patterns, and playbook feedback). `/pb-resume` surfaces it as Step 0, handles findings with sensible defaults (apply obvious fixes, flag complex ones, archive the rest), then strips from pause notes and archives to `memory/lessons.md`. Append-before-strip ordering prevents data loss. Closes the session-to-session feedback loop without new files in `todos/`.

- **Huddle Re-Huddle Mode** — `/pb-huddle --re-huddle "refined question"` reuses the same persona set from the prior huddle with lighter context (skips context loading, shorter persona prompts referencing prior output). Full huddle output format preserved. Natural-language trigger `"re-huddle: ..."` also works. Same-conversation guardrail; falls back to full huddle if prior output can't be found.

- **LLM Coding Guidelines** -- 4 behavioral guidelines for reducing LLM coding mistakes (think before coding, simplicity first, surgical changes, goal-driven execution), sourced from Karpathy's observations. `/pb-llm-guidelines` reference command with playbook cross-references. `/pb-start` now asks for verifiable success criteria.

- **`/pb-threat-hunt`** — 12-step executable security audit methodology with adversarial payload catalog (15 canonicalization variants), 5-level severity rubric, and terminal Definition of Done gate. Multi-language: Go default + Python/Node appendices. Fills the deep-audit gap between `/pb-security` (quick checklists) and incident response. Pattern hardenings: Tests honesty in `/pb-commit` register, generated-artifact awareness in `/pb-claude-project`, DoD checklist convention in `/pb-documentation` and `/pb-standards`, cross-reference from `/pb-security`.

### Fixed

- **`/pb-resume` Step 0 recap flow** — the original Step 0 ordered operations as append→strip→act, causing assistants to mechanically archive findings before addressing them, making the recap a write-only log. Restructured to SURFACE→ACT→ARCHIVE phases with dedup check (skip if already the most recent lessons.md entry), archive-failure handling (don't strip on write errors), and a Recap Disposition summary that closes the loop visibly.

- **Status-line context %** -- `context-bar.sh` read the context window from a model-name case statement with no arm for Opus 4.8 / Fable 5, so those sessions divided usage by 200K (a 1M session at 547K showed 273%). It now reads the real window from the status-line payload's `context_window` object (the `[1m]` tier is not in the model id, so it can't be inferred from the name); falls back to the transcript for older versions. `check-context.sh` (a Stop hook, whose payload carries no `context_window`) reads a window value the status line caches, inferring 1M when usage exceeds 200K otherwise.

## [v2.24.1] - 2026-06-11

Tooling hardening from a model-comparison audit and follow-up code review. No command changes (112).

### Added

- **CI test gate** -- `pytest` now runs in the `deploy-docs` lint job; the test suite previously ran only locally. +18 regression tests pin the fixes below.

### Fixed

- **`check-links.py`** -- a bare `"/"` in the example-skip list matched ~97% of links as substrings, so the checker validated 70 of 2390 links and reported green on broken ones. Restricted the glob; repaired the one real broken link it surfaced.
- **`git-signals.py`** -- fails loud on git errors (was: zeroed reports, exit 0); runs git without a shell (closes a `--since` injection); commit parser rewritten to a record-delimited format that survives empty and SHA-like subjects; high-churn summary reads the correct dict; "last 10" pain-point slice corrected.
- **`evolve.py` / `evolution-trigger-detector.py`** -- tolerate valid unquoted/single-quoted YAML `last_reviewed` dates and non-list `related_commands` (was: crash or silently-deflated stale count).
- **`evolution-log.py`** -- exits non-zero on a failed mutation (was: always 0); accepts an empty `--before`.
- **`evolution-snapshot.py`** -- survives a fresh clone (`mkdir(parents=True)`); `--cleanup` is now wired up.
- **`evolution-diff.py`** -- the report `Generated` field is a timestamp, not the working-directory name.
- **`validate-conventions.py`** -- globs `pb-*.md`, not all markdown, so a stray non-command file can't break the CI count check.

## [v2.24.0] - 2026-06-10 "Ferret"

Q2 2026 evolution -- Opus 4.8 capability refresh, metadata-schema + context hygiene, ops/infra audit. No new commands (112).

### Changed

- **`/pb-voice` v2.2.1** -- related-link swap: drops `pb-think`, adds `pb-handcraft` (completes the voice <-> handcraft bidirectional pair).
- **Capability refresh** -- model-selection guidance to Opus 4.8 GA (`/pb-claude-global` v2.4.0, `/pb-claude-orchestration` v1.3.0, `/pb-evolve` v1.3.0): `/fast` keeps Opus with faster output (no Sonnet downgrade), `[1m]` opts into 1M context, brief Fable 5 forward note (Opus stays the default).
- **Context-layer targets re-baselined** -- global CLAUDE.md ~140->~160 (content confirmed load-bearing by audit), project ~160->~180 (headroom), auto-loaded total ~400->~440 (`/pb-context-review` v2.1.0, `/pb-pause`, `/pb-resume`).

### Fixed

- **Metadata schema drift** -- `tags` was marked required but is absent from all 112 commands and unenforced by tests; set optional in `.playbook-metadata-schema.yaml` and `scripts/evolve.py` (clears 112 spurious "missing tags" flags) and corrected the "13 required fields" docs.
- **`/pb-documentation` v1.1.0** -- bump Node 18 install pins to Node 22 (Node 18 EOL Apr 2025), including the "keep version pins fresh" before/after example that had itself gone stale. Ops/infra cluster (`pb-dr`/`pb-incident`/`pb-hardening`/`pb-database-ops`/`pb-templates`) audited and confirmed current.

## [v2.23.0] - 2026-06-10 "Badger"

The `/pb-forge` lifecycle conductor, review/planning workflow tuning, and gitleaks + CI hardening.

### Added

- **`/pb-forge` v1.0.0** -- lifecycle step-runner that drives the per-deliverable outer arc (think -> ... -> release); executing twin of `/pb-what-next`. Auto-drives mechanical stages, hands off to the inner loop during execute, stops hard at judgment seams and each external action. Arc cursor at `todos/forge/{slug}.md` doubles as the `/pb-resume` hook. Count 111 -> 112.

### Changed

- **`/pb-review` v2.7.0** -- validation gate (re-read self-check before code-mutating auto-fix) and recommended independent second pass (`/code-review`); coverage honesty folded into flow-mapping.
- **`/pb-review-comprehensive` v2.2.0** -- coverage ledger (changed-file -> covering-review map) relocated here as the large-changeset home.
- **`/pb-spec` v1.1.0, `/pb-todo-implement` v1.2.0** -- implementation-notes deviation log written during implementation; Phase 4 STOP gate appends before proceeding.
- **`/pb-handcraft` v1.3.0** -- badge test folded in: the defend-every-line standard frames the whole pass, ambient rather than a separate step.
- **`/pb-what-next` v2.0.1** -- related-link swap (drops `pb-cycle`, adds `pb-forge`).

### Security

- **gitleaks secret scanning** -- `.gitleaks.toml` content-regex allowlist, pre-commit hook, and CI job in `deploy-docs.yml`.

### CI

- **`fetch-depth: 0`** on the lint checkout so gitleaks resolves the push diff range on multi-commit pushes.
- **Dependabot:** `gitleaks-action` 2->3, `checkout` 4->6, `configure-pages` 5->6, `upload-pages-artifact` 4->5, `deploy-pages` 4->5.

## [v2.22.0] - 2026-04-26 "Beaver"

GitHub Artifact Register rollout. One canonical rule in `~/.claude/CLAUDE.md` replaces six divergent local templates; downstream commands point to it instead of restating it; 22 review-producing commands that previously had no rule reference now do.

### Added

- **GitHub Artifact Register rule** in `/pb-claude-global` template (commits, PRs, issues, PR/review/inline comments). Numeric length ceilings (subject-only commits; 0-2 line bodies; 1-paragraph small PRs; one sentence per review-comment finding; sectioned PR only when >3 files OR >1 concern). Strip list (`Co-Authored-By`, `Generated-With`, `🤖 Generated`, thumbs-up/down). Never-write list (narration, severity adjectives, closing summaries, restatements of the diff). Format rule (`<type>(<scope>): <subject>`, atomic, present tense). Splitting rule for large changes.
- **`/pb-handcraft` v1.2.0** -- New Lens 5 *Scope Check* between Clipping (4) and Register (now 6). Codifies "don't explain the reader's own system back to them" with a cut-this-sentence test. Register (6) and Read-Aloud (7) renumbered. Header updated to *The 7-Lens Pass*. New *Review Comment Craft* section parallel to *Submission Quality Gate (Security Reports)*. Read-Aloud sub-check for conversational artifacts (typed-shape vs generated-artifact). Existing in-file references (Lens 2) stay valid. Lens 6 references the global Register rule via single-line pointer.
- **Enforcement test** in `tests/test_command_conventions.py::TestRegisterRuleReference`. Allowlist of 28 artifact-producing commands; each must reference "GitHub Artifact Register". Future maintainers adding a new artifact-producing command must extend the set.

### Changed

- **22 review-producing commands** now reference the global Register rule for review-comment register. Direct review-comment producers (Tier 1, 13): `/pb-review-comprehensive`, `/pb-review-hygiene`, `/pb-review-tests`, `/pb-review-backend`, `/pb-review-frontend`, `/pb-review-infrastructure`, `/pb-review-microservice`, `/pb-review-product`, `/pb-review-docs`, `/pb-review-playbook`, `/pb-security`, `/pb-linus-agent`, `/pb-jordan-testing`. Persona reviewers and design lenses (Tier 2, 9): `/pb-maya-product`, `/pb-kai-reach`, `/pb-sam-documentation`, `/pb-alex-infra`, `/pb-a11y`, `/pb-calm-design`, `/pb-logging`, `/pb-usability`, `/pb-voice`. Each gets a uniform `## Comment Register` section ahead of `## Related Commands`.
- **`/pb-commit` v2.3.0, `/pb-pr` v1.1.0, `/pb-review` v2.6.0, `/pb-cycle` v1.2.0, `/pb-handcraft` v1.2.0, `/pb-review-code` v2.2.0** -- collapse local Register-rule restatements to one-line pointers to the global rule. Six restatements would have required 6-file lockstep updates on every future global-rule edit. Command-specific mechanism (size-tier templates, HEREDOC, lens structure) preserved.
- **`/pb-pr` v1.1.0** -- size-tiered PR templates (small ≤3 files / single concern: 1 paragraph, no headers; large >3 files OR multiple concerns: sectioned form). Drops the always-on Screenshots section. Drops the `## PR Description Guidelines` self-pointing section.
- **`/pb-ship` v1.2.0** -- delegates PR template to `/pb-pr`. Drops the bloated 5-header (Summary/Changes/Review Focus/Test Plan/Ship Review) PR template. Ship-review status moves to `todos/ship-review-*.md` artifacts, not the PR body. Replaces `git add -A` in the feedback-iteration commit pattern with specific-file staging.
- **`/pb-pause` v1.4.0** -- short-break and standard-mode wip commits use `git add <specific files>` instead of `git add -A`. The pb-standards rule "never use git add ." is now applied here too.
- **`/pb-todo-implement` v1.1.0** -- checkpoint and atomic-commit steps use `git add <specific files>` instead of `git add -A`.
- **`/pb-git-hygiene` v1.0.1** -- inline comment documents `git add .` in the fresh-init recipe as a documented exception to the "never `git add .`" rule.

### Notes

Command count unchanged at 111. No breaking changes -- the rule is enforced on artifact production going forward; existing artifacts are not retroactively rewritten. Maintainers regenerating `~/.claude/CLAUDE.md` get the canonical Register rule.

## [v2.21.1] - 2026-04-23 "Otter"

Patch release on the Otter series. Single-command refinement of `/pb-knowledge-transfer` after the v2.21.0 enrichment got a three-persona review. Structural additions, correctness fixes, and a portable recipe replacement; no breaking changes elsewhere in the catalog.

### Changed

- **`/pb-knowledge-transfer` v1.3.0** -- Post-enrichment review pass.
  - **New:** top-level *For the Departing Engineer: Do These Before Friday* section (irreversibility-ordered priority list: inline markers → Section 7 tribal → Section 13 vendor relationships → dependency gotchas → alert signal/noise → reconstructable-from-repo content). The departing engineer is now a first-class user.
  - **New:** *Adversarial / disengaged departure* sub-tier under Tiered KT Modes. Names what changes when the departing engineer does not cooperate: extraction from git/Slack replaces authoring, Section 13 revocation outranks transfer, ungoverned hotspots become dragons for the next owner, Week-1 criteria shift to reconstruction.
  - **Realistic Standard budget:** 1-2 days → 2-3 days with who-writes-what split (Sections 1-2 are receiving-engineer homework; 3/4/7/8/13 are where only the departing engineer can write the tribal half).
  - **Portable co-change recipe.** GNU-awk pipeline replaced with a ~15-line Python recipe that runs on macOS, Linux, and anywhere Python 3 is available.
  - **Batched `git blame`** for bus-factor (`-z | xargs -0 -n 50`). Previous per-file form was slow enough on 200-file modules that readers skipped it.
  - **Mechanical/tribal split** extended to Sections 3 (Data Flows) and 9 (Deployment). Coverage is now 2/3/4/7/8/9/13 -- wherever the tool/tribal gap is load-bearing.
  - **Overridable-default framing** on 80% bus-factor threshold, 3/6/12-month doc-hygiene cadence, and "90 days = stale." The numbers stay as starting points; the framing stops pretending they are rules.
  - **Doc-hygiene reviews** land as calendar invites created during the session, not as unowned checklist items.
  - **New Week-1 exit criterion:** receiver explains a `WHY:`/`DECISION:`/`TRADEOFF:` marker unprompted, without the departing engineer in the room.
  - **Contradiction fixes:** "Sections 1-12" → "1-13", footer classification drop (mismatched frontmatter), version_notes count (four → five), mindset-line referent clarified.
  - **Dropped** repowise references; framing is now tool-neutral.
  - **Merged** "When to Use This Command" and "When to Conduct KT Sessions" -- scenario catalog collapsed to one block, tier decision carried to the Tiered KT Modes section.

### Notes

Command count unchanged at 111. No breaking changes -- `/pb-knowledge-transfer` is additive and reshaping; no skill was renamed, removed, or has a different contract. Users who regenerate their project or global CLAUDE.md see no difference.

## [v2.21.0] - 2026-04-23 "Otter"

Planning workflow refactor plus template hardening consolidation. Named Otter for the theme of disciplined tool use -- skill invocation, subagent output, and fetched-input handling all got sharper rules this cycle.

### Added

- **`/pb-sketch` v1.0.0** -- Decision-fork discovery skill. Extracted from former `/pb-plan` Phases 1-2. Surfaces unknowns, enumerates decision forks with 2-4 options each, recommends picks, produces a sketch artifact. Pairs with `/pb-spec` via the `/pb-plan` wrapper.
- **`/pb-spec` v1.0.0** -- Detailed implementation-plan skill. Extracted from former `/pb-plan` Phases 3-4. Size-gates between small-feature (single plan file) and release-cycle (phase-directory) paths. Scope lock, numbered steps, verification, rollback.
- **`/pb-new-playbook` appendix** -- Scope-locked-passes pattern added as an appendix for review-skill authors.

### Changed

- **`/pb-plan` v2.0.0** -- Rewritten as orchestrating wrapper. Runs `/pb-sketch`, surfaces decisions for user confirmation, runs `/pb-spec`. Typing `/pb-plan` still produces an end-to-end plan, but the flow now has a mid-step interactive decision prompt. Direct readers of the former Phase 1-4 content: see `/pb-sketch` and `/pb-spec`.
- **`/pb-claude-global` v2.2.1-v2.2.5** -- Skill-invocation discipline (v2.2.1), commit-message register (v2.2.2), authorship footer rule (v2.2.3), Read-Regroup-Decide input-handling BEACON (v2.2.4). v2.2.5 compresses the BEACON (13 -> 5 lines) and merges commits Register + Authorship into one bullet.
- **`/pb-claude-orchestration` v1.2.0** -- Output Discipline subsection added to Task Delegation Patterns: accept subagent summaries as context, do not pipe raw tool output back into main conversation. Relocated from `/pb-claude-global` where it failed the day-1 test for users who don't delegate.

### Risks

- `/pb-plan` muscle-memory change. The new mid-step interactive decision prompt is a real behavior shift; users running /pb-plan for muscle memory will encounter it.
- Users who regenerate `~/.claude/CLAUDE.md` get a different base context (151 lines; was 158 in v2.20.0).
- Command count: 111 (+3 new, -1 demoted vs v2.20.0's 109). The demotion is `/pb-review-patterns` folded into `/pb-new-playbook` as an appendix.

### Notes

`/pb-review-patterns` was briefly introduced in v2.21.0-dev as a standalone reference doc, then demoted in this release because one pattern + reserved placeholders didn't earn a file. The scope-locked-passes pattern lives in `/pb-new-playbook` now. Future pattern additions can split back out.

## [v2.20.0] - 2026-04-17 "Pangolin"

First pet-named release. Groups the accumulated v2.19.3-dev work with a capability-trigger evolution for Opus 4.7 GA.

### Added

- **`/pb-caveman` v1.0.0** -- Ultra-minimal filter for ephemeral dev-loop output. Two modes (lite, full). Counterweight to `/pb-handcraft`: scoped to throwaway 1-liners, debug chat, scratch notes, terse code comments, internal tool output. Hard fence against PRs, commits, docs.
- **`/pb-preflight` v1.0.0** -- Pre-ship readiness gate. 30-item binary check across six categories (secrets/auth, data, infra, observability, resilience, launch sanity) in the 5-10 minutes before a production deploy. Terse gate that escalates to `/pb-security` or `/pb-hardening` when a category fails. Includes post-deploy smoke test and 15-minute watch with rehearsed rollback.

### Changed

- **`/pb-caveman` v1.1.0** -- Carve-out for short-form public 1-liners (X/Bluesky replies, single-line social). Lite is default for public, with both user override directions explicit: full opt-in when the broken/caveman vibe is on purpose, lite lock to forbid upshift for a session. Dropped internal contradictions the carve-out exposed.
- **`/pb-plan` v1.1.0** -- `model_hint` sonnet → opus. Architect-tier planning now matches the tier table in generated CLAUDE.md.
- **`/pb-think` v2.1.0** -- `model_hint` sonnet → opus. Deep structured thinking is Architect-tier.
- **`/pb-claude-global` v2.1.0** -- Model Selection section reframed as cost guidance, not harness description. Acknowledges Opus 4.7 GA default, `/fast` (Opus 4.6), and `[1m]` 1M-context variant. Haiku stays subagent-only.
- **`/pb-claude-orchestration` v1.1.0** -- Matching reframe. "Harness Reality" note after the tier table; Context Budget section acknowledges the 1M tier without softening hygiene (compaction is still lossy, every turn still pays tokens).
- **`/pb-evolve` v1.2.0** -- Running examples refreshed to the Opus 4.7 + 1M scenario: evolution-log template, opportunity format, release-notes template, and Scenario B (context window expansion).
- **`scripts/context-bar.sh`** -- Status-line scales to 1M for Opus/Sonnet 4.7 variants (previously only recognized 4.6).

### Notes

Capability trigger for this release: Opus 4.7 went GA as the default coding-session model in Claude Code. The release acknowledges the harness reality rather than restructuring around it -- the three-tier cost model still holds, but the prose is honest about what runs where. May quarterly cycle proceeds on schedule with `/pb-git-signals` + full audit.

Release naming convention shifts to pet names starting here. "Pangolin" for its protective scales (preflight's gate metaphor), deliberate pace (caveman's minimalism), and evolutionary resilience (this cycle).

## [v2.19.0] - 2026-03-27

### Added

- **`/pb-usability` v1.0.0** -- Post-deploy webapp usability audit. Orchestrates existing playbooks (a11y, calm-design, security, performance) alongside native audit sections (first impressions, navigation, forms, content, system feedback, AI readiness, user rights). Quick audit (12 items) and comprehensive modes.

### Changed

- **`/pb-calm-design` v1.2.0** -- Added Section E (Ethical Calm): dark patterns detection, meaningful consent, engagement well-being. Checklist expanded from 10 to 13 questions.
- **`/pb-security` v1.2.0** -- Added User-Facing Trust & Privacy section: privacy policy readability, cookie audit, trust indicators, third-party disclosure, data proportionality, AI transparency.
- **`/pb-performance` v1.1.0** -- Added SEO & LLM Discoverability section: meta tags, structured data, llms.txt, AI crawler policy.

## [v2.18.0] - 2026-03-24

### Added

- **`/pb-handcraft` v1.0.0** -- AI output quality gate. 6-lens pass (convention match, AI tell scan, bloat, clipping, register, read-aloud) for making AI-assisted output indistinguishable from hand-written.
- **`/pb-huddle` v1.0.0** -- Multi-perspective decision session. Persona selection guide for structured multi-persona debate on strategic decisions.

### Changed

- **`/pb-think`** -- Related commands updated: added `pb-huddle` (natural pair), dropped `pb-debug`.

## [v2.17.0] - 2026-03-15

### Overview

**mdbook migration + book site launch.** Replaced MkDocs with mdbook for the reference site. Added a distraction-free book site at playbook.1mb.dev (Cloudflare Pages). Voice cleanup across all 123 files (2220+ em-dashes removed, AI-tell vocabulary cleaned).

### Added

- Book site at playbook.1mb.dev (CF Pages, Tufte typography, 5 chapters)
- CF Pages deploy workflow (triggers on v\* tags + workflow_dispatch)
- Internal link checker in CI pipeline (`scripts/check-links.py`)

### Changed

- **Reference site** migrated from MkDocs to mdbook 0.5.2 + mdbook-mermaid
- **Voice pass** across 123 files -- removed AI-tell vocabulary and em-dashes
- **Deploy gating** -- both sites deploy on v\* tags only (not every push)
- **Cross-linked** reference site intro to book site

## [v2.16.0] - 2026-03-15

### Overview

**Model tier upgrade + 10 review pipeline enhancements.** All haiku model hints upgraded to sonnet. LLM output trust boundary added across review pipeline. Shadow path tracing, scope mode selection, bisectable commits, and recovery-oriented error guidance strengthen planning, testing, and shipping workflows.

### Changed

- **Model tiers:** All 12 haiku model_hint commands upgraded to sonnet (pb-review, pb-commit, pb-preferences, pb-what-next, pb-git-signals, pb-repo-organize, pb-repo-about, pb-setup, pb-doctor, pb-storage, pb-update, pb-ports). Haiku remains valid for subagent delegation.
- **`/pb-review` v2.5.0** -- LLM trust boundary check, diff-aware flow mapping pre-check, critical-severity single-issue surfacing
- **`/pb-review-code` v2.1.0** -- LLM output trust boundary in security checklist, critical-severity individual surfacing
- **`/pb-security` v1.1.0** -- LLM Output Trust sections in Quick Checklist and Deep Dive tiers
- **`/pb-jordan-testing` v1.2.0** -- Shadow path tracing (nil/empty/error), diff-aware test mapping, browser testing guidance
- **`/pb-linus-agent` v1.3.0** -- Single-issue surfacing for automatic rejection criteria
- **`/pb-design-rules` v1.3.0** -- Recovery-oriented errors for human and AI consumers (Rule 10 extension)
- **`/pb-start` v2.2.0** -- Scope mode question (expanding/holding/reducing) clarifies intent before coding
- **`/pb-adr` v1.1.0** -- "What's Intentionally Not Here" section in ADR template
- **`/pb-sam-documentation` v1.2.0** -- Intentional omissions check in completeness review
- **`/pb-commit` v2.2.0** -- Bisectable commit splitting guidance for large changes
- **`/pb-ship` v1.1.0** -- Bisectable commit splitting step before merge (Step 5.0)
- **`/pb-release` v1.2.0** -- Version bump heuristic table (LOC signal + override rules)

## [v2.15.0] - 2026-03-05

### Overview

**Two new commands + two persona sharpening improvements.** Kai Nakamura joins as the 6th persona (distribution & reach). Structured handoff pattern graduated to universal playbook command. pb-review gains a retry circuit breaker. Linus gains an evidence standard.

### Added

- **`/pb-kai-reach` v1.0.0** -- Kai Nakamura persona: distribution & reach review lens (findability, clarity of ask, format fit, shareability)
- **`/pb-handoff` v1.0.0** -- Structured work handoff between contexts with quality gate, two speeds, acceptance criteria, and constraints

### Changed

- **`/pb-review` v2.4.0** -- Added retry circuit breaker: loop detected after 3+ fix-review cycles on same issue, escalates as design question
- **`/pb-linus-agent` v1.2.0** -- Added evidence standard to Lens Mode: observations carry proof when stakes warrant it

## [v2.14.1] - 2026-03-01

### Overview

**New Command: `/pb-repo-polish`** -- AI discoverability audit for repositories. Scores 5 dimensions (search term alignment, README machine-readability, registry presence, metadata completeness, examples quality) on 0-3 rubrics, surfaces usage evidence honestly, and optionally drafts llms.txt and README improvements.

### Added

- **`/pb-repo-polish` v1.0.0** -- Review-type command: scorecard (max 15), concrete rubrics, `--draft` mode for content generation, `--status` mode for fleet view
- Back-link from `/pb-repo-enhance` to `/pb-repo-polish`
- Registered in `docs/command-index.md` (Repository Management table)

## [v2.14.0] - 2026-02-25

### Overview

**Two major command evolutions + DX fixes.** pb-zero-stack expanded to full zero-cost topology thinking tool; pb-voice sharpened with content-level and style pattern detection.

### Changed

- **`/pb-zero-stack` v3.2.0** — Full zero-cost topology (static + edge proxy + CI pipeline), Gist identity, three complexity tiers, product brief extraction, dev-phase decision prompts, ship gate
- **`/pb-voice` v2.0.0** — Detection expanded from 8 to 11 categories (content-level patterns, style/formatting tells, formulaic sections), persona + pb-voice recommended workflow, score thresholds, two-pass audit

### Fixed

- **`scripts/context-bar.sh`** — Scoped transcript lookup to current project instead of most-recent across all projects
- **`commands/reviews/pb-calm-design.md`** — Broken reference `/pb-accessibility` → `/pb-a11y`
- **`tests/`** — 6 pre-existing test failures resolved (stale expectations, extraction bug, overly broad scope)

## [v2.13.3] - 2026-02-22

### Overview

**New Command: `/pb-zero-stack`** — Interactive thinking tool for building $0/month apps on a static site + edge API proxy + CI pipeline topology. Extracted from production N=1 (66 commits, live), designed for N=2 validation.

### Added

- **`/pb-zero-stack`** — Two-phase interactive command: Shape (idea → local dev with mocks in one session) then Deploy (bootstrap checklist when ready). Includes budget math, production lessons placed at decision points, free tier failure mode warnings, and stack-as-unit substitution guidance.
- Back-link from `/pb-patterns-cloud` to `/pb-zero-stack`
- Registered in `docs/command-index.md` (table + New Project Setup workflow)

### Review Notes

- Linus peer review: 6 honesty/precision fixes (reframed scaffold claim, "mostly fits" path, domain cost asterisk, daily data path clarified, scaffold adaptability, free tier failure modes)
- Command count: 100 → 101

## [v2.13.2] - 2026-02-18

### Overview

**Tool-Agnostic Clarity Release:** Clarified that playbooks are universal patterns, not Claude Code-specific. Restructured documentation to emphasize principles (universal) vs. medium (Claude Code). Added comprehensive guide for adapting playbooks to other agentic tools.

Key positioning shift: The playbook works with any agentic development tool. Claude Code is the reference implementation with optional DX enhancements (below). Non-Claude Code users now have explicit adaptation path.

See `/docs/using-with-other-tools.md` for detailed adaptation guides and concrete examples.

### Added

**Optional Claude Code DX Features** *(for Claude Code users)*
- **Lazy MCP tool loading** — `ENABLE_TOOL_SEARCH` env var in settings for on-demand tool loading
- **Context bar status line** (`scripts/context-bar.sh`) — shows branch, uncommitted files, token usage progress bar
- **Context warning hook** (`scripts/check-context.sh`) — advisory warnings at 80%/90% context usage suggesting `/pb-pause`
- **`/pb-review-context`** — audit CLAUDE.md files against conversation history (violated rules, missing patterns, stale content)
- **`/pb-gha`** — structured GitHub Actions failure analysis (flakiness, breaking commits, root cause)
- Updated `pb-setup` with Claude Code DX configuration section
- Updated `install.sh` to symlink DX scripts to `~/.claude/`

## [v2.12.0] - 2026-02-12

### Added

**Phase 1: Context Minimization (Foundation)**
- **BEACON System** — 9 critical guidelines with dual-presence architecture
  - 6 global BEACONs (~/.claude/CLAUDE.md): Preamble, Design Rules, Code Quality, Non-Negotiables, Quality Bar, Model Selection
  - 3 project BEACONs (.claude/CLAUDE.md): Project Guardrails, Audit Conventions, Key Patterns
  - BEACON Quick Reference in memory/MEMORY.md (336 lines of persistent patterns)

- **Four-Layer Context Architecture**
  - Layer 1: Global principles (190 lines, universal across projects)
  - Layer 2: Project structure (178 lines, project-specific)
  - Layer 3: Learned patterns (336 lines, persistent, auto-memory)
  - Layer 4: Session state (durable working-context + ephemeral pause-notes)
  - Enables efficient context management while preserving critical guidance

- **Session State Preservation**
  - Durable working-context.md (survives sessions, updated on releases)
  - Ephemeral pause-notes.md (session-specific, for handoff)
  - Strategic checkpoint system preventing guideline loss

**Phase 2: Session Boundary Protection (Safety)**
- **Enhanced /pb-pause** — Explicit BEACON verification before pausing
  - Step 6.5: Displays all 9 BEACONs and verifies they're loaded
  - Creates BEACON checkpoint in pause-notes
  - Recovery guidance for missing BEACONs
  - File: commands/templates/pb-pause-enhanced.md (370 lines)

- **Enhanced /pb-resume** — Explicit BEACON verification after resuming
  - Step 3.5: Loads all 4 context layers in sequence with progress display
  - Step 3.6: Verifies all 9 BEACONs active after loading
  - Displays context layer loading status (Global → Project → Memory → Session)
  - Recovery guidance for missing BEACONs/layers
  - File: commands/templates/pb-resume-enhanced.md (376 lines)

- **BEACON Verification at Session Boundaries**
  - Comprehensive guide explaining pause/resume cycle with real examples
  - Four-layer loading documentation
  - BEACON mapping to workflow
  - Troubleshooting with 3 common scenarios
  - File: docs/beacon-verification-at-boundaries.md (530 lines)

**Phase 3: Data-Driven Insights (Intelligence)**
- **/pb-git-signals** — New command for analyzing git history
  - Adoption metrics: Which commands/files are touched most frequently
  - Churn analysis: Identifies high-volatility areas
  - Pain point detection: Revert patterns, bug fixes, hotfixes
  - Pain score calculation: Composite metric for troubled areas
  - Snapshot support: Historical comparison capability
  - File: commands/core/pb-git-signals.md (220 lines)

- **GitSignalsAnalyzer** — Analysis engine (440 lines, Python)
  - Four core methods: `_parse_commits()`, `_extract_adoption_metrics()`, `_extract_churn_metrics()`, `_extract_pain_points()`
  - Robust error handling: Timeouts, malformed input, graceful degradation
  - Four output files: adoption-metrics.json, churn-analysis.json, pain-points-report.json, signals-summary.md
  - CLI interface: --since, --output, --snapshot flags
  - File: scripts/git-signals.py

- **Comprehensive Test Suite** — 60+ test cases (400+ lines)
  - Unit tests for all analysis functions
  - Edge case coverage: Empty output, malformed input, special characters
  - Pattern detection accuracy tests
  - Integration tests (full pipeline)
  - File: tests/test_git_signals.py

**v2.12.0 Integration Guide**
- Comprehensive documentation explaining all three phases and integration
  - Phase 1-3 architecture overview
  - Real-world workflow examples (Friday pause → Monday resume)
  - Decision tree for when to use each capability
  - Integration with quarterly /pb-evolve planning
  - FAQ and troubleshooting
  - File: docs/v2.12.0-integration-guide.md (460+ lines)

### Changed

- **Context files updated** with v2.12.0 capabilities
  - .claude/CLAUDE.md: References to BEACON system and git-signals
  - Metadata: All 97 commands now tracked with versioning

- **Command evolution**: Foundation set for quarterly planning
  - /pb-evolve can now use git-signals pain_score_by_file for prioritization
  - Adoption metrics inform which areas are active vs stale
  - Churn analysis guides stability work

### How They Work Together

v2.12.0 implements a complete ecosystem:

1. **Context Minimization (Phase 1)** — 4-layer architecture with 9 BEACONs
   - Efficient context management
   - Guidelines always present (no silent loss)

2. **Session Boundary Protection (Phase 2)** — Verify guidelines at pause/resume
   - Explicit BEACON verification before pausing
   - Load and verify after resuming
   - Prevents context loss during transitions

3. **Data-Driven Planning (Phase 3)** — Git history analysis
   - Weekly trends: "What was hot this week?"
   - Quarterly input: Use signals to prioritize evolution work
   - Ad-hoc investigation: Understand area health

**Real-world integration example**:
- Friday 5pm: Developer uses /pb-pause (verifies all 9 BEACONs)
- Pause-notes documents state and BEACON checkpoint
- Monday 9am: Developer uses /pb-resume (loads 4 layers, verifies BEACONs)
- Full context restored with verified guidelines
- Before Q2 planning: Run /pb-git-signals
- Use pain_score_by_file and adoption metrics to guide /pb-evolve
- Quarterly evolution cycle informed by data

### Backwards Compatibility

✅ No breaking changes. All v2.12.0 features are opt-in:
- Phase 1 (context minimization): Automatic, transparent
- Phase 2 (session verification): Use /pb-pause and /pb-resume when needed
- Phase 3 (git-signals): Run when planning or investigating

Existing workflows continue to work unchanged.

### Migration from v2.11.0

No action required. All features are backwards compatible:
- Global context still loads automatically
- Project context still available
- New capabilities available for opt-in use

Recommended first steps:
1. Read v2.12.0 Integration Guide
2. Try /pb-git-signals on your repository
3. Use /pb-pause at end of workday
4. Use /pb-resume when resuming work

### Files Added

```
Commands:
- commands/core/pb-git-signals.md (220 lines)
- commands/templates/pb-pause-enhanced.md (370 lines) [reference impl]
- commands/templates/pb-resume-enhanced.md (376 lines) [reference impl]

Scripts:
- scripts/git-signals.py (440 lines)

Tests:
- tests/test_git_signals.py (400+ lines)

Documentation:
- docs/v2.12.0-integration-guide.md (460+ lines)
- docs/beacon-verification-at-boundaries.md (530 lines)

Total new code/docs: 3,200+ lines
```

### Metrics

- **Command count**: 86 (v2.10.0) → 97 (current state)
- **New in v2.12.0**: 1 command (pb-git-signals)
- **BEACON system**: 9 guidelines with dual presence
- **Context layers**: 4-layer architecture documented
- **Test coverage**: 60+ tests for git-signals
- **Documentation**: 3,200+ lines of new content

---

### Enhancements (2026-02-14)

**Phase 2 Workflow Integration** — BEACON Verification in Production
- `/pb-pause` Step 6.5: Verify Active BEACONs before pausing
  - Displays all 9 critical guidelines
  - Creates checkpoint in pause-notes
  - Recovery guidance for missing BEACONs
- `/pb-resume` Steps 3.5-3.6: Load and verify context layers and BEACONs
  - Step 3.5: Load all 4 context layers with progress display
  - Step 3.6: Verify all 9 BEACONs active after loading
  - Guided recovery if layers or BEACONs missing

**Phase 3 Workflow Enhancement** — Git-Signals Integration with Evolution
- `/pb-git-signals` complete workflow documentation:
  - Operational Workflow: Weekly/quarterly/ad-hoc adoption patterns
  - Pain Score Response Framework: Decision matrix for acting on signals (0-2/3-5/6-8/9-10)
  - Signal Response Decision Trees: How to interpret adoption, churn, pain signals
  - Integration with `/pb-evolve`: How signals feed into quarterly evolution planning
  - Real-world quarterly planning example (May Q2 cycle walkthrough)

- `/pb-evolve` operationalization for quarterly cycles:
  - Fixed quarterly schedule (Feb 10-15, May 10-15, Aug 10-15, Nov 10-15)
  - Evolution Manager role definition and responsibilities
  - Team coordination framework with review meeting template
  - Pre-evolution checklist (8-point verification)
  - Rollback procedures with snapshot system
  - Evolution metrics framework for measuring success
  - Post-evolution review process
  - Evolution tracking dashboard system

**User Adoption** — v2.12.0 Quick Start Guide
- Progressive disclosure guide for new users
- Level 1 (5-min): What is v2.12.0 and why it matters
- Level 2 (30-min): How each capability works with real examples
- Level 3: References to comprehensive documentation
- Decision tree for capability selection
- Real-world workflow examples (Friday PM → Monday AM)
- FAQ and troubleshooting

### Metrics (v2.12.0 Complete)

- **Commands**: 86 total (19 Opus, 59 Sonnet, 8 Haiku)
- **Metadata coverage**: 100% (all commands have YAML front-matter)
- **Documentation**: 6,400+ lines (integration guide, quick start, guides)
- **Test coverage**: 40+ tests validating metadata consistency
- **Operational procedures**: 3 quarterly cycles documented with examples
- **Breaking changes**: 0 (all features opt-in)

---

## [v2.11.0] - 2026-02-12

### Added

**Phase 1: Multi-Persona Review Architecture (8 new commands)**
- **pb-linus-agent** (v1.1.0) — Pragmatic security & direct technical feedback
  - 584 lines, 18KB, specialized review agent
  - 5 review categories: Correctness & Assumptions, Security Assumptions, Backward Compatibility, Code Clarity, Performance & Reasoning
  - Automatic rejection criteria for critical security issues

- **pb-alex-infra** (v1.1.0) — Infrastructure resilience & failure recovery
  - 438 lines, 18KB, specialized review agent
  - Philosophy: "Everything fails—excellence = recovery speed"
  - Categories: Failure modes, degradation, deployment, observability, capacity planning

- **pb-maya-product** (v1.1.0) — Product strategy & user value focus
  - 1000+ lines, 15KB, specialized review agent
  - Philosophy: "Features are expenses; value determined by users"
  - 6-step decision framework for feature evaluation

- **pb-sam-documentation** (v1.1.0) — Documentation clarity & knowledge transfer
  - 1000+ lines, 21KB, specialized review agent
  - Philosophy: "Documentation is first-class infrastructure"
  - Three-layer documentation approach

- **pb-jordan-testing** (v1.1.0) — Testing quality & reliability review
  - 1200+ lines, 22KB, specialized review agent
  - Philosophy: "Tests reveal gaps, not correctness"
  - Gap detection and failure mode analysis

**Phase 2: Multi-Perspective Review Commands (3 new commands)**
- **pb-review-backend** (v1.1.0) — Combined Alex (infrastructure) + Jordan (testing)
  - 16KB, structured multi-perspective decision tree
  - Methodology for synthesizing infrastructure and testing perspectives

- **pb-review-frontend** (v1.1.0) — Combined Maya (product) + Sam (documentation)
  - 17KB, structured multi-perspective decision tree
  - Product-centric and clarity-centric review synthesis

- **pb-review-infrastructure** (v1.1.0) — Combined Alex (infrastructure) + Linus (security)
  - 18KB, structured multi-perspective decision tree
  - Resilience and security perspective integration

**Phase 3: Outcome-First Workflows**
- **pb-start** (v1.1.0) — Added "Outcome Clarification (Critical)" section
  - 5-step outcome definition: Define outcome, success criteria, approval path, blockers, Definition of Done
  - Template: `todos/work/[task-date]-outcome.md` for documentation
  - Prevents scope creep and "finished but doesn't solve the problem" problems

- **pb-cycle** (v1.1.0) — Added "Step 0: Outcome Verification (Critical)"
  - Placed before self-review to verify problem is solved
  - Enhanced Step 3 peer review to include outcome verification
  - Validates solution before reviewing code quality

- **pb-evolve** (v1.1.0) — Added evolution success criteria validation
  - Three evolution types with measurable success criteria
  - Pre-release checklist requiring success criteria verification
  - Makes evolution cycles accountable to outcomes

**Phase 4: Philosophy Expansion**
- **pb-design-rules** (v1.1.0) — Added philosophy sections to 5 core design rules
  - Rule 1 (Clarity): "Clarity is an act of respect for future readers" → `/pb-sam-documentation`
  - Rule 5 (Simplicity): "Scope discipline and feature-as-expense" → `/pb-maya-product`
  - Rule 9 (Robustness): "Transparency as defense" → `/pb-alex-infra`, `/pb-jordan-testing`
  - Rule 10 (Repair): "Fail loudly at source" → `/pb-linus-agent`
  - Rule 12 (Optimization): "Measure before optimizing" → `/pb-sam-documentation`, `/pb-alex-infra`

**Phase 5: Command Versioning (94 commands, comprehensive tracking)**
- **Version metadata** added to all 94 commands
  - Semantic versioning (MAJOR.MINOR.PATCH)
  - 82 baseline commands: v1.0.0
  - 12 enhanced/new commands: v1.1.0

- **docs/command-changelog.md** — Version history for all commands
  - Catalogs v1.1.0 changes with detailed descriptions
  - Deprecation process documented
  - Breaking changes policy (none in v1.1.0)

- **docs/command-versioning.md** — Versioning guide for users & maintainers
  - MAJOR/MINOR/PATCH bump criteria with examples
  - Migration guide for breaking changes
  - Version stability guarantees

### Changed

- **Command count:** 86 → 94 (8 new review agents + 3 multi-perspective reviews)
- **Model distribution optimized:**
  - Opus: 19 commands (security, reviews, architecture)
  - Sonnet: 59 commands (development, planning, reviews)
  - Haiku: 8 commands (utilities, status checks)

- **Command metadata enhanced:**
  - Added: version, version_notes, breaking_changes fields
  - All 94 commands now have complete YAML front-matter

### Documentation

- **docs/command-changelog.md** — New comprehensive version tracking
- **docs/command-versioning.md** — New semantic versioning guide
- **Related Commands:** Updated all persona commands with cross-references

### Technical

- **No breaking changes** — All v1.1.0 changes are additive (new commands, added sections)
- **Backward compatible** — Existing workflows unchanged; new features opt-in
- **Build validation:** All changes pass linting and documentation build
- **Quality gates:** 253 convention tests pass, metadata consistency verified

---

## [v2.10.0] - 2026-02-09

### Added

- **Self-Evolving Playbook System** — Complete governance infrastructure for quarterly playbook evolution
  - `pb-evolve` playbook: Quarterly capability assessment and playbook regeneration workflow
  - YAML front-matter metadata schema (14 fields) for all 86 commands as single source of truth
  - `evolve.py`: Analysis engine with capability assessment and command validation
  - `parse-metadata.py`: Pure Python metadata parser (no external dependencies)
  - `reconcile-metadata.py`: Metadata-body conflict detection and resolution
  - `cleanup-tags.py`: Auto-generated tag deduplication tool
  - `generate-metadata.py`: Batch metadata generation for all commands

- **Operational Safety & Governance** — Production-ready evolution system with approval gates
  - `evolution-snapshot.py`: Git-backed snapshots with rollback capability
  - `evolution-log.py`: Structured JSON audit trail with pattern analysis
  - `evolution-diff.py`: Markdown diff previews for peer review
  - `evolution-trigger-detector.py`: Automated trigger detection (time, staleness, version, feedback)
  - `test_evolution_execution.py`: 40-test suite validating metadata consistency and dependencies

- **Documentation & Procedures** — Complete operational guide and examples
  - `docs/evolution-operational-guide.md`: 700+ line step-by-step walkthrough (PREPARE, ANALYZE, VALIDATE, APPROVE, APPLY, COMPLETE, ROLLBACK phases)
  - Metadata schema with 14 required fields and complete examples
  - 5 metadata example files showing patterns for different command types

- **Quality Assurance** — Enhanced convention validation
  - Updated `test_command_conventions.py` with metadata-body consistency check
  - All 86 commands now have: Resource Hint, When to Use, Related Commands, metadata front-matter
  - Convention tests wired into CI validation

### Changed

- **pb-evolve.md** — Complete rewrite (620 lines)
  - 10-step executable workflow from PREPARE through ROLLBACK
  - New: Snapshot before evolution, structured logging, diff preview, approval gates
  - Governance procedures for safe quarterly evolution cycles
  - Examples for all tools with expected output

- **Command Metadata** — Applied to all 86 commands
  - YAML front-matter with: name, title, category, difficulty, model_hint, execution_pattern, related_commands, tags, last_reviewed, last_evolved
  - Body Resource Hint verified to match metadata model_hint (38 conflicts reconciled from auto-generation)
  - Tags auto-generated noise removed, clean slate for curation

### Fixed

- **Metadata-Body Conflicts** — Reconciled 38 mismatches between metadata model_hint and body Resource Hint
  - 5 core/preamble: sonnet→opus (upgraded for security)
  - 11 deployment: opus→sonnet (downgraded for efficiency)
  - 17 planning patterns: opus→sonnet (downgraded for efficiency)
  - 5 templates: haiku→sonnet (upgraded for capability)
  - 2 utilities: sonnet→haiku (downgraded for efficiency)

- **Convention Validation** — Updated for 86 commands (was 85 after pb-voice addition)
  - `test_command_conventions.py`: EXPECTED_COUNT updated to 86
  - Added TestMetadataConsistency class to prevent future regressions

### Stats

- **Total commands**: 86 (was 85)
- **New files created**: 14 (6 scripts, 1 test file, 1 operational guide, 4 utilities, plus schema)
- **Commands with metadata**: 86/86 (100%)
- **Model distribution**: 19 Opus, 59 Sonnet, 8 Haiku (optimized for Claude 4.5/4.6)
- **Files modified**: 90+ (all commands + scripts + tests + docs)
- **Theme**: Automated quarterly evolution framework enabling continuous alignment with Claude capabilities

### Breaking Changes

None. All changes are backwards-compatible. Metadata is additive (YAML front-matter prepended to existing command content).

### Migration Notes

- `pb-evolve` should be run quarterly (Feb, May, Aug, Nov) or on major Claude version changes
- First evolution cycle expected Q1 2026 (post-release)
- Snapshot system provides safe rollback if evolution produces unintended changes

---

## [v2.9.0] - 2026-02-07

### Added

- **pb-patterns-resilience** — New focused command for resilience and protection patterns
  - Retry with Exponential Backoff, Circuit Breaker, Rate Limiting, Cache-Aside, Bulkhead
  - Pattern interactions (Circuit Breaker + Retry, Cache-Aside + Bulkhead)
  - Antipattern: Circuit Breaker Gone Wrong
  - ~560 lines extracted from pb-patterns-core by decision context (structure vs protect)

- **test_command_conventions.py** — Pytest convention validation test
  - Validates Resource Hint, When to Use, Related Commands across all commands
  - Complements scripts/validate-conventions.py for CI integration

### Changed

- **pb-patterns-core** — Slimmed from 1,233 to ~650 lines (47% reduction)
  - Resilience patterns extracted to `/pb-patterns-resilience`
  - API Design Patterns (Pagination, Versioning) replaced with cross-reference to `/pb-patterns-api`
  - Cross-references added for moved content

- **pb-patterns** (hub) — Updated for new resilience sub-command
  - Added Section 5: Resilience Patterns
  - Updated Core Patterns description, decision tree, quick reference table
  - Updated common scenarios to reference correct pattern commands

### Stats

- **Total commands**: 84 (was 83)
- **Files modified**: 6
- **New files**: 2 (pb-patterns-resilience.md, test_command_conventions.py)
- **Theme**: Pattern discoverability and context efficiency

---

## [v2.8.1] - 2026-02-07

### Added

- **validate-conventions.py** — Convention regression test script (stdlib-only Python)
  - Validates Resource Hint, When to Use, Related Commands across all 83 commands
  - 244 checks, exits non-zero on failure
  - Wired into CI lint job (`deploy-docs.yml`)

### Fixed

- **pb-new-playbook** — Added missing Resource Hint (was template placeholder)

### Stats

- **Total commands**: 83
- **Files modified**: 3
- **Theme**: Convention regression testing

---

## [v2.8.0] - 2026-02-07

### Added

- **pb-server-hygiene** — Periodic server health and hygiene review
  - 5-phase ritual: snapshot, health signals, drift detection, cleanup, future readiness
  - Weekly/monthly/quarterly cadence with phase mapping
  - Safe cleanup patterns with dry-run-first discipline
  - Drift and bloat detection checklists (disk, service, config, security)
  - Server manifest template for living documentation
  - Red flags section for recognizing neglected servers

### Changed

- **pb-maintenance** — Updated Related Commands (swapped pb-hardening for pb-server-hygiene)
- **pb-hardening** — Added pb-server-hygiene back-link to Related Commands

### Fixed

- **Comprehensive audit** — Cross-references, conventions, deduplication across all 83 commands
  - Added `pb-review-playbook` to command-index.md (orphan fix)
  - Added Related Commands to `pb-patterns-db` (was missing)
  - Fixed 6 bidirectional link failures (pb-security↔pb-review, pb-plan→pb-repo-init, pb-documentation→pb-repo-readme/pb-repo-blog, pb-review-hygiene→pb-repo-organize)
  - Trimmed 11 commands with >5 Related Commands to ≤5 (pb-patterns hub kept 8 sub-command links)
  - Added Resource Hint (model tier) to all 83 commands
  - Added When to Use section to ~40 commands missing it
  - Added Mindset line to 7 utility/template commands
  - Deduplicated ~400 lines: replaced copied content blocks with cross-references in 10 files (pb-start, pb-cycle, pb-resume, pb-pause, pb-commit, pb-maintenance, pb-incident, pb-team, pb-onboarding)

### Stats

- **Total commands**: 83 (was 82)
- **Files modified**: 82
- **Theme**: Server operations, comprehensive audit

---

## [v2.7.0] - 2026-02-07

### Added

- **pb-claude-orchestration** — New orchestration guide for Claude Code
  - Three model tiers: Architect (opus), Engineer (sonnet), Scout (haiku)
  - Task-to-model mapping with decision criteria
  - Task delegation patterns (parallel vs sequential, when to delegate)
  - Context budget management and efficiency principles
  - Playbook-to-model mapping by classification
  - Self-healing behaviors and auto-memory feedback loops
  - Continuous improvement: observe outcomes, record learnings, surface gaps
  - Anti-patterns table for common orchestration mistakes

- **pb-review-playbook** — Quick Review Mode
  - Abbreviated 4-perspective review for 1-3 changed commands
  - Escalation criteria for full review
  - Model delegation hints per review phase (haiku/opus/opus)
  - Self-improvement trigger for systemic patterns

### Changed

- **pb-review-playbook** — Fixed stale category counts
  - Replaced hardcoded counts with dynamic shell command
  - Removed stale "Release (1)" category (merged into deployment in v2.3.0)
  - Added missing "Utilities" category

- **pb-new-playbook** — Resource awareness (v1.0.0 → v1.1.0)
  - Added Resource Hint field to scaffold template
  - Added classification-to-model table
  - Added quality validation: resource hint, context budget
  - Added integration validation: CLAUDE.md regeneration, quick review

- **pb-claude-global** — Template trimmed and enriched
  - Replaced Context Management with Context & Resource Efficiency
  - Added model selection table and continuous improvement directive
  - Merged Commits + PRs into single concise section
  - Trimmed Quick Reference to 8 essential entries
  - Generated CLAUDE.md: 212 → 144 lines (under 150-line target)

### Stats

- **Total commands**: 82 (was 81)
- **Files modified**: 5
- **Themes**: Model orchestration, resource efficiency, operational self-improvement

---

## [v2.6.0] - 2026-02-03

### Added

- **pb-patterns-api** — Response Design section
  - DTO discipline: separate data layer from API contracts
  - Field selection guidance (4 questions per field)
  - List vs. detail response patterns
  - Large field handling (exclude from lists, lazy load, compress)
  - "When NOT to optimize" guardrails
  - TypeScript, Python, Go examples
  - 676 → 845 lines (+25%)

- **pb-patterns-api** — Input Binding Discipline section
  - Mass assignment prevention patterns
  - Allowlisted writable fields per operation
  - Mirror of Response Design: explicit about what goes in, not just out

- **pb-patterns-api** — GraphQL Security section
  - Query depth and complexity limiting
  - Introspection disabled in production
  - Batching attack prevention
  - Field-level authorization

- **pb-security** — Web application vulnerability depth
  - CSRF prevention checklist (7 items + SPA bearer-token note)
  - Open redirect prevention with bypass catalog
  - XXE prevention by language (Python, Node.js, Go)
  - File upload attack catalog (double extensions, polyglot, SVG XSS, ZIP slip)
  - SSRF bypass techniques table with DNS resolution pattern
  - Security headers reference with exact values
  - IDOR, mass assignment, JWT-specific attacks, race conditions (TOCTOU)
  - XSS indirect input sources (WebSocket, postMessage, localStorage)
  - 540 → 660 lines (+22%)

### Changed

- **pb-security** — Deep Dive consolidation
  - Security headers deduplicated (Advanced API Security now cross-references)
  - CSRF contradiction between tiers resolved
  - Go: replaced archived `gorilla/mux` with `net/http` and `go-chi/chi`
  - Added `defusedxml` to Python recommended packages

- **pb-review-code** — API payload awareness
  - Architecture Review: explicit response shapes check
  - Security Review: consolidated API exposure items to cross-reference `/pb-security`
  - Red Flags: oversized API payloads added

- **pb-patterns-api** — Design Rules Applied table
  - Added Separation rule (API contract decoupled from data layer)
  - Updated Clarity rule (response shapes communicate intent)

### Stats

- **Files modified**: 3
- **Net change**: +327 lines across security and API design coverage
- **Commits**: 3

---

## [v2.5.0] - 2026-01-29

### Changed

- **pb-guide** — Removed 847 lines of duplicate async/distributed pattern examples
  - Content now cross-references `/pb-patterns-async` and `/pb-patterns-distributed`
  - Removed Appendix B (redundant with Quick Reference)
  - 1475 → 628 lines (-57%)

- **pb-incident** — Moved on-call scheduling content to pb-sre-practices
  - Now focuses purely on incident response
  - Cross-references `/pb-sre-practices` for on-call setup
  - 893 → 681 lines (-24%)

- **pb-sre-practices** — Received on-call scheduling and setup content
  - On-call rotation structure, tools, expectations
  - Mock incident training guidance
  - 593 → 646 lines (+9%)

- **pb-patterns-core** — Removed duplicate TypeScript/JavaScript examples
  - Kept Python as canonical language per pattern
  - 1306 → 1231 lines (-6%)

- **pb-patterns-distributed** — Condensed duplicate language examples
  - Removed Python Saga Idempotency (kept JS)
  - Condensed JS Outbox to outline (kept Python)
  - 1266 → 1124 lines (-11%)

- **pb-patterns-db** — Removed duplicate JavaScript examples
  - Kept Python connection pooling and denormalization
  - 1113 → 1022 lines (-8%)

- **pb-patterns-security** — Condensed Go OAuth/JWT examples to outlines
  - Kept Python as full examples
  - 929 → 769 lines (-17%)

- **pb-patterns-async** — Condensed Python examples to brief outlines
  - JavaScript is canonical for async patterns
  - Kept unique Python patterns (multiprocessing, Celery)
  - 802 → 705 lines (-12%)

- **Related Commands standardized** — Trimmed to ≤5 items across all commands
  - pb-cycle: 10 → 5
  - pb-what-next: 11 → 5
  - pb-review: 11 → 5
  - pb-review-microservice: 6 → 5
  - pb-repo-docsite: 7 → 5

- **Integration sections trimmed** — Removed verbose workflow diagrams
  - pb-resume: Removed redundant workflow diagram
  - pb-standup: Removed verbose command list

### Stats

- **Total lines**: 44,251 → 42,605 (-1,646 lines, -3.7%)
- **Files modified**: 15
- **Commits**: 8

---

## [v2.4.0] - 2026-01-29

### Added

- **pb-maintenance** — New command for production maintenance patterns
  - Question-driven maintenance philosophy
  - Tier-based scheduling (daily/weekly/monthly)
  - Database maintenance patterns (PostgreSQL focus)
  - Backup verification strategy (3-2-1 principle)
  - Health monitoring dimensions
  - Alerting quality checklist

- **pb-hardening** — SSL certificate and certbot patterns for Docker
  - SSL certificate access for containers with fixed GID
  - Certbot renewal hooks for Docker service coordination
  - Additional auditd rules (Docker config, sudoers)
  - Troubleshooting table for common issues

- **pb-sre-practices** — Server migration checklist
  - Full database dump/restore patterns
  - Post-migration verification queries
  - New server security verification table
  - Rollback plan guidance

- **pb-cycle** — Context checkpoint step (Step 7)
  - Signs of context filling up with concrete thresholds
  - Natural breakpoints guidance
  - Updated Quick Cycle Summary

- **pb-plan** — Context-efficient plan structure
  - Principles for resumability without full reload
  - Directory structure with done/ folder for archives
  - Updated master tracker template with Current Status section

- **pb-claude-global** — Context management section
  - Subagent usage for exploration
  - Context exhaustion recovery patterns
  - Updated output checklist with 2K token target

- **pb-claude-project** — Conciseness guidelines
  - 2K token / 150 line target
  - Keep vs move to docs/ guidance
  - Aggressive trimming examples

### Changed

- **pb-observability** — Added cross-reference to pb-maintenance
- **pb-dr** — Added cross-reference to pb-maintenance
- **pb-incident** — Added cross-reference to pb-maintenance (prevention)
- **pb-resume** — Added context efficiency guidance
- **pb-pause** — Added context state preservation guidance

### Stats

- Total commands: 81 (was 80)
- Files modified: 12
- Themes: Operations lifecycle, Context efficiency

---

## [v2.3.0] - 2026-01-24

### Changed

**Documentation Hygiene & Consistency**

Addresses periodic review findings to improve maintainability and reduce drift.

- **Removed hardcoded counts** — README and docs no longer reference specific command counts
  - Prevents maintenance burden when adding/removing commands
  - Uses generic language ("comprehensive set" instead of "78 commands")

- **Fixed broken mkdocs links** — 3 links in technical-blog.md corrected
  - Now point to quick-ref pages instead of non-existent command files

- **H1 title consistency** — Fixed bold formatting in pb-guide.md
  - Standard: `# Title` (no bold, no special formatting)

- **Standardized Related Commands** — Renamed "See Also" to "Related Commands" in 4 files
  - pb-design-rules, pb-preamble-async, pb-preamble-decisions, pb-preamble-power

- **Category consolidation** — Merged release/ into deployment/
  - pb-release.md moved to commands/deployment/
  - 9 categories reduced to 9 (release was single-file category)

- **Trimmed verbose pattern files** — 876 lines removed (21% reduction)
  - pb-patterns-distributed: 1521 → 1266 lines (-17%)
  - pb-patterns-db: 1452 → 1113 lines (-23%)
  - pb-patterns-async: 1070 → 802 lines (-25%)
  - Removed redundant Go Examples sections, kept representative examples

### Added

- **"When to Use" sections** — Added to 15 commands for better discoverability
  - development: pb-commit, pb-cycle, pb-debug, pb-pr
  - deployment: pb-incident, pb-database-ops, pb-dr, pb-hardening, pb-sre-practices
  - core: pb-documentation
  - reviews: pb-security
  - people: pb-onboarding, pb-knowledge-transfer
  - repo: pb-repo-init, pb-repo-organize

### Command Count

- Commands: 78 (unchanged)
- Categories: 9 (release/ merged into deployment/)

---

## [v2.2.0] - 2026-01-24

### Added

**Playbook Philosophy Evolution**

Integrates three foundational concepts into the playbook DNA:

- **Guardrails section** — Added to `/pb-claude-global` and `/pb-claude-project` templates
  - 4 universal rules for global (verify before done, preserve functionality, plan multi-file changes, git safety)
  - 5 project-specific constraints template (infrastructure, dependencies, ports, design system, data safety)

- **MLP Quality Bar** — Added Section VII to `/pb-standards`
  - 3 criteria: daily use without frustration, recommend without apology, smallest complete thing
  - Mindset shift table: MVP thinking vs MLP thinking
  - "Build less. Care more." discipline

- **Genesis & Hierarchy** — Added to README.md
  - Why this playbook exists (genesis statement)
  - Document hierarchy: Project > Global > Playbook precedence

### Changed

- `/pb-claude-global` template streamlined, target reduced from 300 to 150 lines
- `/pb-standards` section numbering updated (VII → VIII for SDLC Discipline)
- Global CLAUDE.md: removed Technology Guidelines (project-level concern)

### Philosophy

This release elevates the playbook DNA from:
- Preamble + Design Rules

To:
- Preamble (how we think) + Design Rules (what we build) + Guardrails (what we protect) + Quality Bar (when we're done)

---

## [v2.1.0] - 2026-01-21

### Added

**Operational Automation Patterns**

Selective imports from `everything-claude-code` analysis to add automation capabilities while preserving philosophy-first approach.

- **`/pb-learn`** — New command for capturing reusable patterns from sessions
  - Error resolutions, debugging techniques, workarounds, project conventions
  - Project-local storage (`.claude/patterns/`) by default
  - Global storage (`~/.claude/learned/`) with `--global` flag
  - Comprehensive template and real-world examples

- **`hooks/` directory** — Hook patterns documentation
  - README explaining Claude Code hook lifecycles (PreToolUse, PostToolUse, PreCompact, SessionStart, Stop)
  - Example patterns for console.log detection, tmux reminders, session state preservation
  - Copy-and-adapt approach (not auto-installed)

### Changed

- **`/pb-review-code`** — Added approval decision matrix and review verdicts
  - Severity mapping: Critical (MUST) → Warning (SHOULD) → Suggestion (CONSIDER/NIT)
  - Explicit verdicts: APPROVED, CONDITIONAL, BLOCKED
  - Example verdict format for consistent reviews

- **`/pb-resume`** — Added session state preservation guidance
  - What to preserve before compaction (state, decisions, blockers, next steps)
  - Strategic compaction timing (good vs bad transition points)
  - Session notes template
  - Cross-reference to hooks for automation

- **`/pb-debug`** — Added cross-reference to `/pb-learn` for pattern capture
- **`/pb-cycle`** — Added cross-reference to `/pb-learn` for pattern capture

### Command Count

- Before: 72 commands
- After: 73 commands (+1 new command)

---

## [v2.0.0] - 2026-01-21

### Breaking Changes

#### Thinking Partner Consolidation
- **REMOVED**: `/pb-query`, `/pb-ideate`, `/pb-synthesize`
- **ADDED**: `/pb-think` — Unified thinking command with modes
  - `/pb-think` (default) — Full cycle: ideate → synthesize → refine
  - `/pb-think mode=ideate` — Divergent exploration
  - `/pb-think mode=synthesize` — Integration and combination
  - `/pb-think mode=refine` — Convergent refinement

#### Review Command Hierarchy
- **REMOVED**: `/pb-review-cleanup` (merged into pb-review-hygiene)
- **CHANGED**: `/pb-review` now acts as orchestrator, guiding users to specialized review commands
- **CHANGED**: `/pb-review-hygiene` now covers both code quality and operational readiness

#### Category Reorganization
- **MOVED**: `/pb-knowledge-transfer` from development → people
- **MOVED**: `/pb-design-language` from development → planning

### Improvements

- All review commands now have Related Commands sections
- Removed emojis from titles for consistent text-only style
- Fixed cross-reference issues in pb-hardening and pb-sre-practices
- Added Related Commands to all repo commands
- Added Related Commands to pb-context
- Fixed structure consistency in pb-review-docs, pb-review-tests, pb-review-product

### Command Count

- Before: 75 commands
- After: 72 commands (-3 due to consolidation)

---

## [v1.9.0] - 2026-01-20

### Added

**Production Readiness & Operational Excellence**
- Added 5 new commands for production operations and security:
  - `/pb-hardening` — Server, container, and network security hardening
  - `/pb-secrets` — Secrets management lifecycle (SOPS, Vault, rotation, incident response)
  - `/pb-sre-practices` — SRE operational practices (toil, error budgets, on-call health)
  - `/pb-dr` — Disaster recovery planning (RTO/RPO, backups, game days)
  - `/pb-database-ops` — Database operations (migrations, backups, performance, failover)

**`/pb-hardening` (Security Hardening)**
- Server setup: SSH hardening, UFW firewall, fail2ban, auditd
- Docker container security: cap_drop ALL, no-new-privileges, non-root users, read-only fs
- Network isolation: internal Docker networks, service authentication, port exposure rules
- Host hardening: kernel parameters, automatic security updates
- Pre-deployment and post-deployment security checklists
- Defense-in-depth philosophy

**`/pb-secrets` (Secrets Management)**
- Secrets hierarchy: local dev → CI/CD → staging → production
- SOPS + age encryption workflow with detailed setup guide
- HashiCorp Vault patterns for dynamic secrets
- Cloud secrets managers comparison (AWS, GCP, Azure)
- Rotation strategies: manual checklist, automated, zero-downtime
- Incident response: immediate rotation, investigation, prevention tools

**`/pb-sre-practices` (SRE Practices)**
- Toil identification and reduction with tracking templates
- Error budget policies: healthy, concerning, critical, exhausted
- Capacity planning with forecasting and quarterly review templates
- Service ownership model with handoff protocol
- Blameless culture and psychological safety
- On-call health: rotation patterns, load metrics, burnout prevention
- Operational review cadence: weekly, monthly, quarterly, annually

**`/pb-dr` (Disaster Recovery)**
- RTO/RPO definitions with business alignment guidance
- Backup strategies: 3-2-1 rule, immutable backups, verification
- Failover procedures: manual runbook, automated, DNS-based
- Recovery testing: game day exercises, chaos engineering, tabletop exercises
- Data recovery workflows: point-in-time, file system, application state
- Communication templates: status page, stakeholder, customer email
- DR plan template for critical services

**`/pb-database-ops` (Database Operations)**
- Migration patterns: expand/contract for zero-downtime schema changes
- Backup operations: automated scripts, verification, retention policies
- Performance baselines and query optimization guidelines
- Connection pooling with PgBouncer configuration patterns
- Common runbooks: slow queries, connection exhaustion, replication lag
- Failover procedures for high availability
- Production checklist for database deployments

### Documentation

- Updated command-index: Added Security & Hardening section, expanded Release & Operations
- Created new command category structure for operations-focused commands

### Status

- 73 commands across 10 categories
- Complete production readiness workflow
- Defense-in-depth security approach integrated

---

## [v1.8.0] - 2026-01-20

### Added

**Repository Documentation Infrastructure**
- Added `/pb-repo-docsite` — Transform project documentation into professional static sites
  - Tech stack selection: Hugo (Go), MkDocs (Python), Docusaurus (Node.js)
  - Phase workflow: Infrastructure → Migration → Content → Hygiene → Release
  - CI/CD templates for GitHub Pages deployment
  - Mermaid diagram support across all SSGs
  - Editorial guidelines aligned with `/pb-documentation` standards

**`/pb-repo-docsite` Features**
- Transformation workflow for existing markdown docs
- Greenfield setup for new projects
- Tech-specific appendices (setup, config, workflows)
- Content migration map (ALLCAPS → lowercase-hyphenated)
- Standard 10-12 page documentation structure
- Anti-patterns and troubleshooting sections
- Integration with `/pb-repo-enhance` suite

### Status

- 68 commands across 10 categories
- Complete repository documentation workflow
- Standardized docsite transformation across projects

---

## [v1.7.0] - 2026-01-19

### Added

**Frontend & Fullstack Quality**
- Added 5 new commands for frontend development and debugging:
  - `/pb-patterns-frontend` — Mobile-first, theme-aware frontend architecture patterns
  - `/pb-design-language` — Project-specific design specification template
  - `/pb-a11y` — WCAG 2.1 AA accessibility guidance and testing
  - `/pb-patterns-api` — REST, GraphQL, gRPC design patterns
  - `/pb-debug` — Systematic debugging methodology

**`/pb-patterns-frontend` (Frontend Architecture)**
- Component patterns: atomic design, compound components, container/presentational
- State management: location decision tree, server vs client state, URL state
- UI states: loading, error, empty states with code examples
- Form patterns: layout, validation, multi-step forms
- Performance: code splitting, lazy loading, memoization
- Theming: design tokens, dark mode, skinnable interfaces
- Responsive: mobile-first breakpoints, fluid typography, container queries

**`/pb-design-language` (Design Specification)**
- Bootstrap template for new projects
- Voice & tone guidelines
- Color, typography, spacing, motion tokens
- Component vocabulary standardization
- Constraints documentation (what we don't do)
- Decision log for rationale

**`/pb-a11y` (Accessibility)**
- Philosophy: semantic HTML first, ARIA as enhancement, keyboard-first
- WCAG 2.1 AA baseline with 2.2 recommended enhancements
- Semantic structure, interactive elements, focus management
- Screen reader support, color/contrast, motion considerations
- Tiered testing tools and manual testing checklist

**`/pb-patterns-api` (API Design)**
- Decision framework: REST vs GraphQL vs gRPC
- REST patterns: resource naming, HTTP methods, status codes
- Error handling, pagination, versioning strategies
- Authentication: API keys, JWT, OAuth 2.0
- Rate limiting and GraphQL patterns

**`/pb-debug` (Debugging Methodology)**
- 6-step process: reproduce, isolate, hypothesize, test, fix, prevent
- Techniques: print, debugger, network, database, performance
- Frontend debugging: DevTools, network waterfall, React/Vue DevTools
- Common bug patterns and production debugging

### Documentation

- Added `docs/recipes.md`: Pre-built command sequences for common scenarios
- Added `docs/frontend-workflow.md`: Complete frontend development guide
- Updated command-index: Added all 5 new commands
- Updated pb-patterns: Added pb-patterns-frontend and pb-patterns-api
- Updated pb-what-next: Added frontend development recommendations
- Updated pb-testing: Added pb-a11y for accessibility testing
- Updated pb-guide: Added v1.7.0 commands to phase integrations

### Maintenance

- Removed hardcoded version references and command counts for maintainability

### Status

- 67 commands across 10 categories
- Complete frontend development workflow
- Accessibility-first approach integrated

---

## [v1.6.0] - 2026-01-19

### Added

**Session Management & Shipping Workflow**
- Added 2 new commands for development lifecycle management:
  - `/pb-pause` — Gracefully pause work, preserve context for later sessions
  - `/pb-ship` — Complete shipping workflow from code-complete to production

**`/pb-pause` (Session Management)**
- 7-step pause checklist: preserve state, update trackers, review docs, update context, update CLAUDE.md, document handoff, cleanup
- Standardized pause notes location (`todos/pause-notes.md`)
- Quick pause flow for short breaks
- Extended pause checklist for vacations/handoffs
- Integrates with `/pb-resume` as session boundary bookends

**`/pb-ship` (Complete Shipping Workflow)**
- Phase 1: Foundation — Quality gates + basic self-review
- Phase 2: Specialized Reviews (optimally ordered):
  - `/pb-review-cleanup` (code quality first)
  - `/pb-review-hygiene` (project health)
  - `/pb-review-tests` (coverage)
  - `/pb-security` (vulnerabilities)
  - `/pb-logging` (standards, optional)
  - `/pb-review-docs` (accuracy)
- Phase 3: Final Gate — `/pb-review-prerelease` + go/no-go decision
- Phase 4: PR & Peer Review — Create PR, peer review, iterate, get approval
- Phase 5: Merge & Release — Merge, deploy, verify, summarize
- Issue tracking template for review findings
- Escape hatch for trivial changes (typos, comments)
- Philosophy: "review does not harm, better safe than sorry"

### Documentation

- Updated README: Development commands 11→12
- Updated command-index: Added pb-pause, pb-ship to workflow tables
- Updated integration-guide: Command count 60→62, updated development flow
- Updated workflows: Daily workflow now shows pb-pause/pb-ship
- Updated pb-resume: Added pause notes reading, references pb-ship

### Status

- 62 commands across 10 categories
- Complete session management (pause ↔ resume)
- Complete shipping workflow (reviews → PR → release)
- All quality gates passing

---

## [v1.5.1] - 2026-01-17

### Added

**Thinking Partner Commands**
- Added 3 new commands establishing Claude as a self-sufficient thinking partner:
  - `/pb-query` — Multi-pass query processing (draft → critique → refine) for expert-quality answers
  - `/pb-ideate` — Divergent exploration with 6 lenses for option generation (10+ options before evaluating)
  - `/pb-synthesize` — Integration mode for combining multiple inputs into coherent, actionable insight

**Thinking Partner Stack**
- Complete cognitive mode framework:
  - Divergent: `/pb-ideate` (explore options)
  - Integration: `/pb-synthesize` (combine insights)
  - Adversarial: `/pb-preamble` (challenge assumptions)
  - Convergent: `/pb-plan`, `/pb-adr` (decide and structure)
  - Refinement: `/pb-query` (polish output)

### Documentation

- Updated README: Added thinking partner commands to Core Foundation (now 7 commands)
- Updated command-index: Added Thinking Partner section with stack diagram
- Updated integration-guide: Command count 55→60, added Cluster 9 (Thinking Partner)

### Status

- 60 commands across 10 categories
- Complete thinking partner methodology
- All quality gates passing

---

## [v1.5.0] - 2026-01-12

### Added

**Design Rules Framework Integration**
- Integrated 17 classical design rules as foundational technical framework alongside Preamble
- Created `/pb-design-rules.md` (23KB) with complete design rules philosophy
  - 4 clusters organizing 17 rules: Clarity, Simplicity, Resilience, Extensibility
  - Decision framework for rule trade-offs
  - 5 real-world implementation examples
- Created `/docs/design-rules-quick-ref.md` for daily reference lookup
  - Quick table of all 17 rules
  - Decision tree for which rules apply when
  - Trade-off matrix for conflicting rules
  - Failure mode diagnosis

**Framework Integration Across 50+ Commands**
- Updated all 51 command files to reference Design Rules
- Every command now explicitly shows which design rules apply to its domain
- Integration across all command categories:
  - Core commands (4): Added design rules context
  - Planning commands (10): Show design rules for architectural decisions
  - Development commands (9): Design rules checks in iteration cycle
  - Deployment commands (2): Simplicity vs Robustness trade-offs
  - Release commands (1): Robustness and clarity in release process
  - Review commands (10): Design rules language for code review
  - Repository commands (6): Clarity and representation rules
  - People commands (3): Technical excellence + psychological safety
  - Templates (1): Design rules in onboarding context

**Documentation Enhancement**
- Enhanced README.md to prominently feature both Preamble and Design Rules
  - Reframed overview to present two complementary frameworks
  - Updated key capabilities to show which framework enables each one
  - Restructured principles section to show integration
  - New principle: Preamble + Design Rules enable autonomy + soundness
- Enhanced docs/index.md as documentation site home
  - Dual framework introduction with equal prominence
  - New section: "The Two Frameworks Enable Each Other"
  - Detailed explanation of how frameworks complement each other
  - Updated all 5 key principles to show both framework perspectives
  - New 6th principle: Integration as one system
- Updated mkdocs.yml site description to reference both frameworks
- Enhanced working context (todos/1-working-context.md) development guide

### Documentation

- Added comprehensive design rules reference guide for daily use
- Enhanced project README to show complete philosophy (Preamble + Design Rules)
- Updated documentation site home to feature both frameworks
- All command documentation now reference applicable design rules

### Mission Alignment

- Clarified core mission: "Complete framework for development workflows, anchored in peer collaboration (Preamble) and technical design principles (Design Rules)"
- Verified every command embodies both frameworks
- Both frameworks now visibly foundational across all entry points (README, docs, mkdocs)

### Status

- 50+ commands across 9 categories
- Complete Preamble + Design Rules integration
- Production-ready documentation
- All quality gates passing

---

## [v1.4.1] - 2026-01-12

### Fixed

**CI/CD & Automation**
- Updated GitHub Actions artifact actions from v3 to v4 for compatibility
- Made CI/CD workflow more resilient to metadata extraction warnings
- Disabled redundant `validate-metadata` workflow, consolidated to `deploy-docs` only
- Added `scripts/` directory to deployment workflow trigger paths
- Enhanced `deploy-docs` triggers to include README.md and script changes

**Scripts & Quality**
- Resolved f-string syntax error in `generate-quick-ref.py` script
- Improved metadata extraction robustness to handle field errors gracefully
- Corrected markdown linting error in `/pb-what-next.md` command

**Documentation**
- Updated mkdocs site description from 45 to 47 commands
- Improved documentation formatting to fit YAML line length requirements

### Status

- All v1.4.0 features stable and production-ready
- CI/CD pipeline optimized and resilient
- No breaking changes; patch-level fixes only

---

## [v1.4.0] - 2026-01-12

### Added

**Context-Aware Command Discovery**
- `/pb-what-next` command for intelligent playbook recommendations
  - Analyzes git state (branch, changed files, commits)
  - Detects workflow phase (START, DEVELOP, FINALIZE, REVIEW, RELEASE)
  - Generates ranked recommendations with confidence scores (0.6-1.0)
  - Provides time estimates and reasoning for each recommendation
  - Support for verbose mode showing detailed analysis traces

**Metadata Extraction & Validation Pipeline** (Phases 1-2)
- Automated metadata extraction from command markdown files
- Confidence scoring system (89% average) for extraction quality
- Validation rules with quality gates (0.80 minimum threshold)
- Quick-reference generator for workflows and decision trees
- JSON metadata structure driving all discovery tools

**CI/CD Automation Workflow**
- `.github/workflows/validate-metadata.yml` for automated quality gates
- Multi-stage pipeline: Extract → Validate → Generate → Report
- Quality metrics reporting with per-field confidence breakdown
- Automatic quick-reference generation on every push to main
- Failure blocking for deployments when quality gates not met

**Production Quality Enhancements**
- Comprehensive unit tests (`tests/test_analyze_context.py`): 17 test classes, 80%+ coverage
  - Git state analysis, workflow phase detection, file type categorization
  - Recommendation generation, confidence scoring, output formatting
  - Error handling for edge cases (missing files, invalid JSON, git failures)
- Enhanced documentation for `/pb-what-next` with real-world examples
  - 4 workflow scenarios (START/DEVELOP/FINALIZE/RELEASE phases)
  - Output interpretation guide, troubleshooting section, tips & best practices
  - Expanded from 217 to 451 lines (+234 lines)
- Code consolidation and cleanup
  - Created `scripts/playbook_utils.py` for shared utilities
  - Eliminated 519+ lines of code duplication across 4 scripts
  - Unified logging, metadata loading, and constants management
  - Reduced maintenance burden and improved consistency

### Documentation

- Enhanced `/commands/development/pb-what-next.md` with comprehensive usage guide
- Added `.playbook-metadata.json` for command metadata reference
- Added `.playbook-quick-ref.md` auto-generated quick reference guide
- Added `/docs/metadata-extraction.md` for metadata extraction and authoring guide
- Phase review documents: `todos/PHASE3-REVIEW.md`, `todos/PHASE4-REVIEW.md`
- Pre-release cleanup review: `todos/PRE-RELEASE-CLEANUP.md`

### Fixed

- Updated `.gitignore` with Python cache patterns (`__pycache__/`, `*.py[cod]`, `.pytest_cache/`, etc.)
- Consolidated error handling across all Python scripts
- Fixed incomplete command references in pattern guides
- Corrected script imports for consistency
- Removed temporary build artifacts from repository

### Testing

- 17 test classes covering all `/pb-what-next` functionality
- 40+ test methods with parametrized test scenarios
- Mock-based testing for git commands (no repository dependencies)
- Edge case coverage: missing files, invalid JSON, git failures, timeouts
- Syntax validation: All tests compile and ready for pytest execution
- Target: 80%+ pragmatic coverage (critical paths + workflows + error handling)

### Performance & Quality

- All scripts tested and working correctly
- Metadata extraction completes in <1 second
- Validation reports generated with detailed confidence metrics
- No security issues found (no hardcoded credentials or secrets)
- No duplication remaining (consolidation reduced by 379 lines)
- Repository ready for production use

## [v1.3.0] - 2026-01-12

### Added
- **Example Projects**: Three complete, production-ready examples demonstrating playbook patterns:
  - Go Backend API (Go 1.22 + PostgreSQL): REST API with connection pooling, graceful shutdown, table-driven tests
  - Python Data Pipeline (Python 3.11 + SQLAlchemy): Async event processing pipeline with aggregation
  - Node.js REST API (Node.js 20 + TypeScript): Type-safe Express API with request tracing and structured logging
- **Playbook in Action Guide**: Comprehensive walkthrough (`docs/playbook-in-action.md`) showing:
  - Real-world workflows using `/pb-start`, `/pb-cycle`, `/pb-pr` with three example projects
  - Step-by-step development scenarios and common patterns
  - Testing, code quality, and deployment strategies for each stack
- **Example Integration**: Updated command-index with references to example projects
- **Project Templates**: Complete Dockerfile, docker-compose, Makefile, and documentation templates

### Documentation
- Added `docs/playbook-in-action.md`: Real-world playbook usage guide with complete examples
- Updated `docs/command-index.md`: Added Example Projects section with links and quick reference
- Each example project includes comprehensive README and DEVELOPMENT.md guides

### Fixed
- Go Backend API: Updated to Go 1.22 for PathValue support in HTTP routing
- Node.js API: Added missing TypeScript type definitions (@types/pg, @types/uuid, @types/supertest)
- Node.js API: Updated npm ci syntax to --omit=dev for production builds
- All examples: Validated with docker-compose, endpoints tested and working

### Validation
- All 3 example projects tested with docker-compose
- Go Backend API: Health check and CRUD endpoints verified
- Node.js API: TypeScript compilation and test suite passing
- Python Pipeline: Async pipeline execution validated
- Total: 5375+ lines of code and documentation across 28 new files

### Deferred to v1.3.1
- GitHub Discussions community infrastructure
- Community contribution guidelines (`/docs/community.md`)
- Case study templates and community project showcase
- Additional documentation and integration examples

## [v1.2.1] - 2026-01-11

### Added
- **Release Automation**: `scripts/release.sh` for automated version management and git tagging
- **Git Configuration**: `.gitattributes` for consistent line ending normalization (LF)
- **Command Structure Guidelines**: Enhanced `CONTRIBUTING.md` with detailed command creation standards

### Documentation
- Added command structure requirements: title, overview, sections, examples, checklists
- Added linting standards and formatting guidelines for command files
- Added pre-submission checklist for contributors
- Added example command template

### Changed
- Extended CI/CD pipeline (`.github/workflows/deploy-docs.yml`) to validate both `docs/` and `commands/` directories
- Enhanced contributor documentation with command structure expectations

### Fixed
- Established line ending normalization via `.gitattributes` to prevent CRLF issues across platforms

## [v1.2.0] - 2026-01-11

### Added
- **Pattern Library**: 4 pattern family commands (async, core, database, distributed)
- **Structured Implementation**: `pb-todo-implement` with checkpoint-based review
- **Knowledge Transfer**: `pb-knowledge-transfer` for team handoff
- **Logging Standards**: `pb-logging` for audit and compliance
- **Documentation Pipeline**: Mkdocs + GitHub Pages deployment
- **CI/CD Integration**: Automated lint, build, and deploy workflow

### Fixed
- Resolved duplicate `/pb-incident.md` (kept deployment version, deleted release version)
- Recategorized `/pb-knowledge-transfer` from Team & Growth to Development
- Removed broken INTEGRATION-SUMMARY.md reference

### Changed
- Removed emojis from all playbook commands for text-only style
- Updated command count references for dynamic flexibility

### Documentation
- Created `.github/CONTRIBUTING.md` with contribution guidelines
- Published docs site at https://vnykmshr.github.io/playbook/
- Added command-index, integration-guide, decision-guide, workflows, faq, best-practices, checklists, glossary

## [v1.1.0] - Earlier

- Initial release with 25 core commands

---

## How to Update This File

When releasing a new version:

1. Add new section at top: `## [vX.Y.Z] - YYYY-MM-DD`
2. Use these categories as needed:
   - **Added**: New features/commands
   - **Changed**: Modifications to existing commands
   - **Fixed**: Bug fixes and corrections
   - **Removed**: Deleted commands or features
   - **Deprecated**: Commands marked for removal in future versions
   - **Documentation**: Docs-only changes
   - **Security**: Security-related fixes

3. Keep "Unreleased" section at top for in-progress work (remove when releasing)

4. Link versions at bottom: `[vX.Y.Z]: https://github.com/vnykmshr/playbook/releases/tag/vX.Y.Z`

---

[v2.39.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.39.0
[v2.38.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.38.0
[v2.37.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.37.0
[v2.36.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.36.0
[v2.35.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.35.0
[v2.34.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.34.0
[v2.33.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.33.0
[v2.32.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.32.0
[v2.31.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.31.0
[v2.30.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.30.0
[v2.29.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.29.0
[v2.28.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.28.0
[v2.27.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.27.0
[v2.26.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.26.0
[v2.25.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.25.0
[v2.24.1]: https://github.com/vnykmshr/playbook/releases/tag/v2.24.1
[v2.24.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.24.0
[v2.23.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.23.0
[v2.22.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.22.0
[v2.21.1]: https://github.com/vnykmshr/playbook/releases/tag/v2.21.1
[v2.21.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.21.0
[v2.20.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.20.0
[v2.19.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.19.0
[v2.18.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.18.0
[v2.17.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.17.0
[v2.16.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.16.0
[v2.15.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.15.0
[v2.14.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.14.0
[v2.13.3]: https://github.com/vnykmshr/playbook/releases/tag/v2.13.3
[v2.13.2]: https://github.com/vnykmshr/playbook/releases/tag/v2.13.2
[v2.12.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.12.0
[v2.11.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.11.0
[v2.10.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.10.0
[v2.9.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.9.0
[v2.8.1]: https://github.com/vnykmshr/playbook/releases/tag/v2.8.1
[v2.8.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.8.0
[v2.7.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.7.0
[v2.6.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.6.0
[v2.5.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.5.0
[v2.4.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.4.0
[v2.3.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.3.0
[v2.2.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.2.0
[v2.1.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.1.0
[v2.0.0]: https://github.com/vnykmshr/playbook/releases/tag/v2.0.0
[v1.9.0]: https://github.com/vnykmshr/playbook/releases/tag/v1.9.0
[v1.8.0]: https://github.com/vnykmshr/playbook/releases/tag/v1.8.0
[v1.7.0]: https://github.com/vnykmshr/playbook/releases/tag/v1.7.0
[v1.6.0]: https://github.com/vnykmshr/playbook/releases/tag/v1.6.0
[v1.5.1]: https://github.com/vnykmshr/playbook/releases/tag/v1.5.1
[v1.5.0]: https://github.com/vnykmshr/playbook/releases/tag/v1.5.0
[v1.4.1]: https://github.com/vnykmshr/playbook/releases/tag/v1.4.1
[v1.4.0]: https://github.com/vnykmshr/playbook/releases/tag/v1.4.0
[v1.3.0]: https://github.com/vnykmshr/playbook/releases/tag/v1.3.0
[v1.2.1]: https://github.com/vnykmshr/playbook/releases/tag/v1.2.1
[v1.2.0]: https://github.com/vnykmshr/playbook/releases/tag/v1.2.0
