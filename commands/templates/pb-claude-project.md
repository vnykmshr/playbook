---
name: "pb-claude-project"
title: "Generate Project CLAUDE.md"
category: "templates"
difficulty: "beginner"
model_hint: "sonnet"
execution_pattern: "sequential"
related_commands: ['pb-claude-global', 'pb-claude-orchestration', 'pb-context', 'pb-onboarding', 'pb-greenfield']
last_reviewed: "2026-12-24"
version: "1.6.0"
version_notes: "v1.6.0: A root AGENTS.md is imported by the generated file, which repeats nothing it says. An override is worded as replacing the global rule: nothing enforces precedence. A Custom (Manual) line that is now false is shown old and new, and changes only on the author's yes. Regenerating keeps the AGENTS.md import, and a plain link to it does not count as one. The checklist accepts a Custom line the author approved changing. Commands is left out when AGENTS.md holds them all, and a .claude/CLAUDE.md that links to AGENTS.md is a stop."
breaking_changes: ['Generated skeleton drops Testing, Environment and Session Quick Start (restated Commands); Tech Stack and Structure become optional', 'No per-commit state in the generated file -- the Status line and Current version are gone; the working context is linked instead']
---
# Generate Project CLAUDE.md

Generate a project-specific `.claude/CLAUDE.md` by analyzing the current project structure, tech stack, and patterns.

**Purpose:** Create project-specific context that complements global CLAUDE.md with details relevant to THIS project.

**Philosophy:** Project CLAUDE.md should capture what's unique about this project (tech stack, structure, commands, patterns) so Claude Code understands the project context across sessions.

**Context efficiency:** This file is loaded into every session. Keep it **under 200 lines**, Anthropic's published target; longer files consume more context and reduce adherence. Move reference material to `docs/` and link it.

**Mindset:** Apply `/pb-design-rules` thinking (clarity over cleverness): generated context should be immediately useful, not comprehensive.

**Resource Hint:** sonnet - project analysis and template generation from existing structure.

---

## When to Use

- Setting up a new project for Claude Code workflow
- After major project restructuring
- When onboarding to an existing project
- Periodically to refresh project context as it evolves

---

## Analysis Process

### Step 0: Read the File You Are About to Replace

Regeneration overwrites. Before analyzing anything, read the existing `.claude/CLAUDE.md` if there is one, and inventory what must survive.

```bash
grep -n '^## ' .claude/CLAUDE.md 2>/dev/null
ls -l AGENTS.md CLAUDE.md .claude/CLAUDE.md 2>/dev/null
grep -n '@.*AGENTS.md' CLAUDE.md 2>/dev/null
```

**The contract, in one line:** this command owns the structural sections; the author owns every `## Custom (Manual)` block, and those are carried across verbatim.

Copy each `## Custom (Manual)` block out before you write, and paste it back into the generated file unchanged. Do not paraphrase, reorder, or "improve" it: it is there because analysis could not derive it.

A `## Custom (Manual)` line the global file now carries is shown to the author, never dropped. A `## Custom (Manual)` line that is now false, or that the author asks to change, is shown old and new; it changes only on the author's yes.

**If the existing file has hand-written content that is *not* under that marker**, stop and resolve it before regenerating. Three outcomes, in order of preference:

1. It is derivable from the project, or the global file already carries it and it adds nothing for this project: let generation reproduce it, and drop the hand-written copy.
2. It is knowledge analysis cannot reach (tribal conventions, gotchas, a rule that lives in someone's head): move it under `## Custom (Manual)` first, then regenerate.
3. It is reference material rather than per-turn context: move it to `docs/` and link it. The line budget below is the forcing function.

**If the project root has an `AGENTS.md`**, Claude Code stops reading it once a CLAUDE.md exists. The generated file opens with `@../AGENTS.md` (an import path resolves from the importing file) and repeats nothing `AGENTS.md` says, unless a root `CLAUDE.md` already imports it, a symlink makes the two one file, or the existing file says why it does not import it. If `.claude/CLAUDE.md` is itself a link to it, stop and ask the author: writing the generated file would overwrite `AGENTS.md`.

A file that cannot survive its own generator is a defect in one of them. Resolve which, rather than hand-editing forever.

### Step 1: Read the Project

Read the manifests, build files, CI config, README and CONTRIBUTING. The model generating this file can find the stack and the layout in one pass, and so can the model that will read it, so record only what that reader would **not** find in one pass or would get wrong:

- The commands that actually work (build, test, lint, run), verified by running them
- Paths that are generated output and must never be edited or committed
- Conventions, couplings and gotchas: files that change together, ordering rules, what a green CI run does *not* prove
- Guardrails: what needs the owner's approval before it is touched

Stack and structure earn a line only where the manifests mislead: a vendored fork, a monorepo whose root manifest is not the build, a directory whose name lies about its contents.

### Step 2: Point at State, Do Not Copy It

If a working context exists (`todos/*working-context*.md`), link it from the generated file. Do not copy its version, commit, counts or status into this file: state changes every commit, this file is loaded every session, and a stale claim here is read as fact until someone regenerates. The working context is refreshed by `/pb-context`; this command does not touch it.

---

## Generate CLAUDE.md

Create `.claude/CLAUDE.md` with this structure. Every section is optional except Commands, which goes too when `AGENTS.md` holds them all; delete what the project does not need, the `@../AGENTS.md` line included when Step 0 does not call for it.

````markdown
@../AGENTS.md

# [Project Name] Development Context

> Generated: YYYY-MM-DD · Global guidelines: ~/.claude/CLAUDE.md
> Current state: `todos/<working-context file>` (if the project keeps one)

[One or two lines: what this project is, and anything about it a reader would get wrong from the README.]

---

## Commands

```bash
[command]           # Run tests
[command]           # Lint/format
[command]           # Build / run
```

[Only non-obvious notes: a command that must run before another, one that is slow, one whose green result proves less than it looks.]

---

## Generated Artifacts (do not commit)

[Paths that are build or generated output, never source. Delete this section if none.]

---

## Relevant Playbooks

| Command | Relevance |
|---------|-----------|
| `/pb-guide` | SDLC tiers; language gates in Appendix C |
| `/pb-patterns-[type]` | Applicable patterns |

---

## BEACON: Project Guardrails

- **Dependency lock** - No new dependencies without approval
- **Infrastructure lock** - No Docker/DB/environment changes without approval
- **Data safety** - No database deletions without explicit approval
[Customize; remove what does not apply.]

---

## Custom (Manual)

[Preserved on regeneration. Everything analysis cannot derive belongs here:
project conventions, known gotchas, files that must be touched together, decisions whose
rationale lives nowhere else.]

---

## Overrides from Global

[Each intentional deviation from ~/.claude/CLAUDE.md, named. Delete if none.]
- **Commits:** `module:` prefix on every commit, replacing the global `<type>(<scope>):` format

---

*Regenerate with `/pb-claude-project` when project structure changes significantly.*
````

The `BEACON:` prefix is a reader's marker for load-bearing sections, matching the global file. It has no mechanical effect: the root CLAUDE.md is re-read from disk after compaction whatever its headings say.

---

## Conciseness Guidelines

**Target: under 200 lines.** The test for every line is the global file's derive-or-decide test: would the model reading this file find it in the repo in one pass, or do it by default? Then it is a passenger. A line the global file already carries, adding nothing for this project, is a passenger; a line that narrows or extends it to this project stays; a deliberate deviation goes under `## Overrides from Global`.

**Keep:** commands that work, generated paths, guardrails, conventions and couplings, overrides.

**Never:** anything that changes per commit (version, SHA, test count, status). It goes stale in a file loaded every session, and a stale fact here is read as current. Link the working context instead.

**Move to `docs/`:** API reference, architecture explanations, full environment variable lists, extended examples, history.

```markdown
# Before
## Environment Variables
The following environment variables are required for the application to function...
[20 lines]

# After
See `.env.example`. Critical: `DATABASE_URL`, `API_KEY`, `JWT_SECRET`
```

---

## Output Location

Write to: `.claude/CLAUDE.md` in project root

```bash
mkdir -p .claude
# Write generated content to .claude/CLAUDE.md
```

If file exists, back it up and diff afterwards; the backup is worthless if nobody compares:

```bash
cp .claude/CLAUDE.md .claude/CLAUDE.md.backup
# ... generate ...
diff .claude/CLAUDE.md.backup .claude/CLAUDE.md
```

Read the diff for content that vanished rather than changed. Anything lost that was not
derivable belonged under `## Custom (Manual)` and did not get there: fix that, not the
output. Delete the backup once the diff is clean. If the file is untracked
(`git ls-files --error-unmatch .claude/CLAUDE.md` fails), the backup is its only history:
copy it to `~/.claude/backups/<project>/CLAUDE.md.YYYYMMDD-HHMMSS` (`mkdir -p` the directory
first) and keep it.

---

## Verification Checklist

- [ ] **Under 200 lines**
- [ ] Every command listed was run and works
- [ ] No per-commit state (version, SHA, counts, status) in the file
- [ ] Every line passes derive-or-decide
- [ ] **Every `## Custom (Manual)` block is present as Step 0 left it**: diff against the backup and confirm nothing vanished
- [ ] A root `AGENTS.md` is imported or symlinked, or the file says why not
- [ ] No hand-written content survives *outside* that marker; if any does, it was resolved via Step 0's three outcomes rather than left to erode

---

## Customization

Hand-written content goes under `## Custom (Manual)`, the section in the generated
structure above, inventoried by Step 0 and verified by the checklist. That is the whole
mechanism; there is nowhere else that survives a regeneration.

What belongs there:

- **Team conventions** specific to this project
- **Known gotchas** or quirks
- **Files that must be touched together** and other tribal ordering rules
- **Architecture decisions** not captured elsewhere
- **Integration details** (external services, APIs)

What does not: anything analysis can derive (stack, structure, commands, CI): let
generation own it, so it updates itself. And anything a reader consults rather than needs
every turn: that goes to `docs/` and gets linked.

---

## Maintenance

**Regenerate** after a structural change: new tooling, a moved build, a new generated path. Minor changes go under `## Custom (Manual)` or wait for the next regeneration; a hand edit outside that marker is overwritten by the next run.

---

## Integration with Global

Project CLAUDE.md complements global:

```
~/.claude/CLAUDE.md          → Universal principles (commits, PRs, design rules)
.claude/CLAUDE.md            → Project specifics (commands, guardrails, conventions)
```

**Precedence:** Nothing enforces precedence: name each deviation under `## Overrides from Global` and word it as replacing the global rule.

**Example override:**
```markdown
## Overrides from Global

- **Commits:** `[JIRA-123]` prefix on every commit, replacing the global `<type>(<scope>):` format
- **Testing:** Skip E2E tests locally; CI handles them
```

---

## Related Commands

- `/pb-claude-global` - Generate/update global CLAUDE.md
- `/pb-claude-orchestration` - Model selection and resource efficiency guide
- `/pb-context` - Project working context template
- `/pb-onboarding` - New developer onboarding
- `/pb-greenfield` - New project from an idea (hands off to this command for the project CLAUDE.md)

---

## Example: Python FastAPI Project

````markdown
# UserService Development Context

> Generated: 2026-01-13 · Global guidelines: ~/.claude/CLAUDE.md

FastAPI service for user accounts. Async throughout; the sync SQLAlchemy session in `app/legacy/` is the exception, not a pattern.

---

## Commands

```bash
make dev            # Start with hot reload
make test           # pytest -- needs `docker compose up db` first
make lint           # ruff + mypy
make migrate        # alembic upgrade head
```

---

## Generated Artifacts (do not commit)

- `alembic/versions/*_autogen.py` -- review, rename, then commit; never commit raw
- `openapi.json` -- built by `make docs`

---

## BEACON: Project Guardrails

- **Migration lock** - No schema change without a reviewed migration
- **Dependency lock** - No new dependencies without approval

---

## Custom (Manual)

- `app/models/` and `alembic/versions/` change together; a model edit without a migration passes tests and fails deploy
- Rate limits live in `config/limits.toml`, not in code

---

## Relevant Playbooks

| Command | Relevance |
|---------|-----------|
| `/pb-guide` | SDLC tiers; Python gates in Appendix C |
| `/pb-patterns-db` | Database patterns |
````

---

*This command generates project-specific Claude Code context through systematic analysis.*
