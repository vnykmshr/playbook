---
name: "pb-desk"
title: "Desk: Private Durable State Beside a Repo"
category: "development"
difficulty: "advanced"
model_hint: "sonnet"
execution_pattern: "interactive"
related_commands: ['pb-pause', 'pb-resume', 'pb-secrets', 'pb-security']
last_reviewed: "2026-12-23"
version: "1.0.0"
version_notes: "v1.0.0: A private GitHub repo that keeps an allowlisted copy of hand-written state a project's repo does not, beside the project or nested under its ignored todos/, with guards that refuse before anything lands or leaves and an offline drill. Scripts in scripts/desk/. A watch glob that matches a dir holding a listed path reports it at every sync. The sync and push guards give gitleaks names and every file type; the push guard also gives it commit messages, identities and the remote ref name."
breaking_changes: []
---
# Desk: Private Durable State Beside a Repo

A desk is a private GitHub repo that keeps a copy of the hand-written state a project's own repo does not: notes, archives, a local instruction file, untracked config with no other copy. A list you write, `ALLOWLIST`, names every path it may hold, and its scripts refuse anything else before it is committed or pushed.

**Skip it** when nothing hand-written lives outside the repo, or those files already have a backup you trust (a second copy is a second thing to keep private). Project memory under `~/.claude/projects/` belongs in a `~/.claude` desk, if you keep one: a project desk is only for that project's own files.

**Resource Hint:** sonnet - a fixed procedure; the judgment is yours, one line of the list at a time.

**Tool-agnostic:** a desk is plain git and bash: bash 3.2 or later, git 2.23 or later, jq, rsync, gitleaks 8.19 or later and the GitHub CLI (`gh`). Claude Code users invoke as `/pb-desk`. Parts marked *(Claude Code)* apply only to its `~/.claude` directory.

---

## Mindset

Apply `/pb-design-rules` thinking: fail noisily and early (a script refuses before anything lands) and simple by default (a copy, not a sync engine). Apply `/pb-preamble` thinking to each line of the list: its reason must still hold.

---

## When to Use

- A project holds private files that would cost real work to rebuild and do not belong in its repo: a recap archive, a decision log, a local instruction file, notes.
- `/pb-pause` offers one because such files exist and nothing backs them up.
- Your `~/.claude` holds instructions, memory and settings you wrote by hand *(Claude Code)*.

---

## Shape

- **Sibling (the default).** A private repo `<repo>-desk`, cloned beside the project, never inside it, so a tool that walks the project never reads its files twice. Files are copied into a mirror dir the list names, such as `tree/`.
- **Nested, only if you want the desk inside the project.** It sits at `<project>/todos/<name>/`, and a `.gitignore` the project tracks ignores it (`todos/` or `todos/<name>/`). It is edited in place, so there is nothing to sync. `check.sh` refuses it anywhere else, and when the ignore rule comes from `.git/info/exclude` or a global excludes file, which another clone would not have.

The repo holds durable public material and the desk durable private material, the recap archive in `todos/done/` among it. The rest of `todos/` (plans, drafts, pause notes) is the session layer, which a desk usually leaves out.

**Copy model (sibling).** The live files stay where your tools expect them and are the source. `bin/sync.sh` copies exactly the listed paths into the mirror: an edit made in the mirror is lost at the next sync, and a file deleted at the source is deleted in the desk, so a `D` line in `git status` is a loss to check before committing. Restore is the reverse, after reading the diff, and never overwrites a live file.

---

## ALLOWLIST

One line per path, `path<TAB>reason`, relative to the source (sibling) or the desk root (nested). A path uses only `A-Z a-z 0-9 . _ / -`: no globs, spaces, `..` or `.git`. Directives:

| Line | Meaning |
|------|---------|
| `# sub:<TAB>dir` | Sibling: the mirror dir, once |
| `# src:<TAB>path` | Sibling: the source (`~/`, absolute, or relative to the desk), once |
| `# excluded:<TAB>path<TAB>reason` | A path left out on purpose |
| `# filter:<TAB>path<TAB>name` | Store a named filter's output of `path` as the listed `<stem>.fragment.<ext>` |
| `# watch:<TAB>glob` | Sibling: after a sync, report each non-empty dir the glob matches that is neither listed nor excluded; `*` only as a whole path part. A dir that holds a listed path can be neither listed nor excluded (the lines would nest), so a glob that matches it reports it at every sync: watch below it or name its siblings |
| `# layout:<TAB>nested` | A nested desk: no `sub`, `src`, `filter` or `watch`, and each path is a top-level entry |

Filters are defined in `lib.sh`, so the list stays data and runs no code. One ships, `claude-settings` *(Claude Code)*: it keeps `permissions.deny` and `hooks` (both required) and `statusLine` and `attribution` when present, so a restore brings back no allow rule, plugin or environment variable.

**What goes in.** A path is in when losing it would cost real work to rebuild and it does not belong in the repo. Working files (plans, drafts, pause notes) usually fail that test. Create proposes each candidate with its reason, and you decide each line: the list holds only the lines you accepted. At each drill, read every line again and drop one whose reason no longer holds.

Create proposes, for a project desk: the recap archive (`todos/done/lessons.md` by default), a local instruction file (`.claude/CLAUDE.md` *(Claude Code)*) and a notes or `memory/` dir. For a `~/.claude` desk *(Claude Code)*: `CLAUDE.md`, `memory/`, `settings.fragment.json` with `# filter:<TAB>settings.json<TAB>claude-settings`, and `# watch:<TAB>projects/*/memory`.

**Dropping a path.** Move its line to `# excluded:` with why it was dropped, rather than delete it: a deleted line makes `pre-push` refuse an unpushed commit that added or changed the path. Delete the `# filter:` line that stores it, if any. Then remove the path from the desk before the next sync, or `check.sh` refuses it as tracked but unlisted. Sibling: `git rm -r <sub>/<path>`, then `bin/sync.sh`. Nested: the desk's copy is the live file, so move it out of the desk first, then `git rm -r --cached <path>` and `bin/check.sh`.

**Never-list.** `lib.sh` fails these names whatever the list says (content is gitleaks' job): `.env` files and `.envrc`; key and certificate files (`id_*`, `.pem`, `.key`, `.p12`, `.pfx`); `credentials`; `.netrc`, `.pgpass`, `.npmrc`; shell and REPL history; `.jsonl` transcripts; logs; gitleaks configs; MCP configs (`.mcp.json`, `.claude.json`); `settings.local.json`; and private-notes paths under `todos/` (`todos/scratchpad`, `todos/*.local`).

**Unsafe:**

- a symlink in a desk, or a dir entry where one file would do;
- copying a secret to back it up, or another repo's gitleaks allowlist;
- a remote anyone but you can read;
- running a desk's scripts, list or hooks before reading them, on a restore or a sync;
- pulling into a desk outside a restore;
- a sibling desk under a path a tool walks: it is read twice.

---

## Guards

- **`bin/sync.sh`**, the primary guard. On a staging copy, before anything lands, it refuses a malformed list, a missing source path, a symlink, a nested `.git`, a never-list name, a filtered file that lacks a key it needs, and any gitleaks finding in a file or a name, the file types gitleaks skips (`.svg`, `.pdf`, lock files) included; exit 3 means gitleaks is not installed. Then it runs `check.sh`.
- **`bin/check.sh`** needs no source, so it runs on a fresh clone. Only the desk's own files and listed paths may be present, tracked or not; no links or gitlinks; no ignored file in the mirror (anywhere, in a nested desk), and no gitleaks config at the desk root, ignored or not; every listed path present; for a nested desk, the placement above. It warns when `core.hooksPath` is not `.githooks`, and when a script differs from the playbook's copy (`PB_DESK_SRC`, else the checkout `~/.claude/commands/pb-desk.md` links to).
- **`.githooks/pre-push`**, the second net, for commits made by hand. It allows a push only to a GitHub repo, and asks GitHub on every push: visibility `private`, not a fork, forking off (a personal account's repo cannot turn it off, and only its collaborators can fork it), no forks, no deploy keys, and you the only collaborator; an answer it cannot read refuses the push. Then it runs `check.sh`, refuses a merge commit or a ref that is not a commit (an annotated tag included), which it cannot check in full, and checks each commit the remote lacks: modes, never-list names, and each path against that commit's `ALLOWLIST` and listed or excluded in the pushed one. gitleaks is given all the push sends: files of every type, file and dir names, commit messages and headers, author and committer, and the remote ref name.

**Limits.** gitleaks finds secrets, not who a note is about: visibility is the only control on who reads the desk. The hook checks at push time and cannot undo a later change of visibility or access. For a new branch or tag it counts a commit under the remote's tracking refs as already there, and those refs come from the fetch URL: keep one URL for fetch and push, and run `git fetch --prune` before the first push to a new repo and after another clone force-pushes. An update is checked past the remote's tip for that branch alone, or in full when that tip is not fetched, so a branch rebuilt over a merge the remote already holds is refused. A push whose commits sit on both sides of a `# sub:` change is refused, so push before renaming the mirror dir. It does not check org members or installed GitHub Apps; the drill does, by hand.

**What gitleaks cannot see.** A secret in compressed or re-encoded content (an archive, UTF-16, the data inside an image or a PDF) passes both guards. A secret right after a letter, a digit or `_` can pass too, in a name (`old_<token>.md`) or in a file: many rules need a break before it. In a file type gitleaks skips, a secret also passes when only a rule tied to a file name would catch it, or when it falls where gitleaks cuts a long input. Push options (`git push -o`) are not given to a hook. A push that skips the hook is not checked: `--no-verify`, another client, or one that git runs where it finds no `.githooks`, such as inside `.git`, in a worktree whose commit has none, or from another dir with `--git-dir`.

**Finding what was refused.** A gitleaks refusal never prints the match, which can be a file or branch name. In bash, at the desk root:

```bash
. bin/lib.sh
# "a secret in a name, message or file of <range>": the type and id of each object that holds one
for o in $(git rev-list --objects --no-object-names <range>); do
    git cat-file -p "$o" | leaks_all true 2>/dev/null || echo "$(git cat-file -t "$o") $o"
done
# "leaks found" alone from pre-push, or from sync.sh for a listed path: the rule, file and line
leaks git . --log-opts="--root --text --no-renames <range>" --report-format json --report-path - | jq -c '.[] | {RuleID, File, StartLine, Commit}'
leaks dir <live path> --report-format json --report-path - | jq -c '.[] | {RuleID, File, StartLine}'
```

If the loop prints nothing, read the remote branch name, then each file name and email in the range. When `sync.sh` says "a secret in a name or a file" and `leaks dir` finds nothing, run `leaks_all true < <file>` on each file of a type it skips, then read the file names. Rewrite the commit that holds the secret before pushing again; a secret already pushed is rotated.

---

## Create

1. `gh repo create <owner>/<repo>-desk --private` (an external action: confirm first), then `gh repo view <owner>/<repo>-desk --json visibility` reads `PRIVATE`.
2. Clone it beside the project, or for a nested desk at `<project>/todos/<name>` once a `.gitignore` the project tracks ignores that path. From a playbook checkout's `scripts/desk/`, copy `lib.sh`, `sync.sh`, `check.sh` and `drill.sh` into `bin/`, and `pre-push` into `.githooks/`. For a nested desk, check that no tool or workflow writes unlisted files into the desk (a render step, a cache): `check.sh` refuses them.
3. Write `ALLOWLIST` from the lines you accepted, a `README.md` (what is tracked, what is not, how to refresh, how to restore each listed path) and a `.gitignore` (`.DS_Store`). A global excludes file can hide a listed path: `check.sh` reports it as gitignored, and a negation in the desk's `.gitignore` brings it back.
4. `git config core.hooksPath .githooks`; `bin/sync.sh` (sibling); read every line of `git status --short`; commit; `bin/drill.sh`; push (confirm first).

---

## Pause and Resume

At each pause, for every desk: run `bin/sync.sh`, or `bin/check.sh` for a nested desk (it has nothing to sync); a `drift:` line names a desk script that differs from the playbook's copy, so copy the playbook's file over it and run that step again until no drift line is left, and after any copy `bin/drill.sh` exits 0; read `git status --short`, where a `D` line is a loss to check; commit; after `git fetch`, `git rev-list HEAD..@{u}` prints nothing (a commit you did not make is an incident, not a merge); push, confirmed. On resume, after a fetch, `git rev-list --count @{u}..HEAD` is 0, or push.

---

## Drill

`bin/drill.sh` copies the desk to a temp dir and plants one fault per guard: an untracked file, a malformed line, a never-list name, a symlink, a gitlink, and a secret for each scan in `sync.sh` (for a nested desk, sync's refusal instead). Each must be refused with its exit code and message. It also checks that `pre-push` is wired, never writes the desk, and exits 1 naming each item that got through. Run it after Create and after any script change. By hand:

1. Restore: clone the remote into a scratch `HOME` (a nested desk into `todos/<name>` of a scratch project inside it, as Restore says) and read it, scripts and hooks included, before running `bin/check.sh` (exit 0); compare the listed paths with the live ones, then remove the scratch `HOME`.
2. Who can read the remote: review org members and installed GitHub Apps with access to it.
3. The list: does each line's reason still hold?

---

## Restore

Clone the desk into a scratch dir (a nested desk into `todos/<name>` of a scratch git project whose tracked `.gitignore` ignores `todos/`) and read it, scripts and hooks included, before running anything. Run `bin/check.sh`. For each listed path, diff the desk's copy against the live one and copy back only what you mean to, never over a live file you have not read. A `.fragment.` file is merged into its live file by hand; for `settings.fragment.json`, that is `~/.claude/settings.json` *(Claude Code)*. Then remove the scratch dir (for a nested desk, the scratch project): it holds every listed file.

---

## Definition of Done

- [ ] The remote reads `PRIVATE`, and the first push passed `pre-push`
- [ ] Every ALLOWLIST line is one you accepted, with its reason
- [ ] `bin/check.sh` exits 0 with no drift line
- [ ] `bin/drill.sh` exits 0, and the hand items are done
- [ ] The README says how to restore each listed path

---

## Related Commands

- `/pb-pause` - Offers a desk when private state has no backup
- `/pb-resume` - Resuming after a break, when the push check above runs
- `/pb-secrets` - Where secrets live instead of a desk
- `/pb-security` - The wider review a private repo does not replace

---

*Keep what costs work to rebuild. Decide every line. Refuse before it lands.*
