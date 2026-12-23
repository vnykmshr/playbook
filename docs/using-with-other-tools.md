# Using Playbooks with Other Tools

The commands are plain Markdown. Claude Code is the default install; Codex, Pi and other tools that read `~/.agents/skills` have their own install target.

---

## Install

Claude Code, in `~/.claude`:

```bash
./scripts/install.sh
```

Codex, Pi and other tools that read `~/.agents/skills`:

```bash
./scripts/install.sh --target agents
```

| Tool | Start a command | Reads |
|------|-----------------|-------|
| Claude Code | `/pb-start add login` | `~/.claude/commands`, `~/.claude/skills` |
| Codex | `$pb-start add login` | `~/.agents/skills` |
| Pi | `/skill:pb-start add login` | `~/.agents/skills` |

The `agents` target writes one small skill per command. Each names the command file in your clone, and the model reads that file when the skill starts, so keep the clone where it is. One install serves every tool that reads the folder.

Pi shows the model a short list of the commands, which it can start from plain words ("review this for security"). Start any other by name with `/skill:pb-x`; the [command index](command-index.md) lists them all. Codex ignores the setting that hides them. If you installed from main before this list existed, run the install line again.

- **Update:** after `git pull`, edited commands are live. Run the same install line again for new, renamed or retired ones, and after moving the clone. The Pi gate below is a copy: copy it again when a pull changes it.
- **Uninstall:** `./scripts/uninstall.sh` clears both places. Folders the installer did not make are never replaced or removed.

Checked in December 2026 with Codex CLI 0.180.0 and Pi 1.11.0. On Pi, commands were run with DeepSeek. On Codex, all commands are listed and loaded; running one with a Codex model is untested.

### Another tool

Gemini CLI and opencode document `~/.agents/skills` as a skills folder; neither has been tested here. If a tool reads skills from its own folder and that folder does not exist yet, link it to the shared one:

```bash
ln -s ~/.agents/skills <the tool's skills folder>
```

If the folder exists, link the `pb-*` folders into it one by one. A tool with no skills support can still be told to read a file: `commands/development/pb-start.md`.

---

## Know What Stops a Push

Some commands push, publish and release. What asks you first depends on the tool:

| Tool | Before an external action |
|------|---------------------------|
| Claude Code | Its permission prompts, plus the [gate hook](https://github.com/vnykmshr/playbook/blob/main/hooks/README.md#external-action-gate) once you wire it |
| Pi | Nothing by default. Install the [gate extension](https://github.com/vnykmshr/playbook/blob/main/hooks/README.md#external-action-gate-for-pi) |
| Codex | Nothing from the playbook. By default its sandbox keeps the network off and asks before a command leaves it. Nothing asks with the network on, with full access, or for a command you saved an allow rule for; with auto-review on, a reviewer model answers instead of you |
| Others | Nothing from the playbook. Check the tool's own approval settings |

---

## Global Instructions

The commands assume a few standing rules: how to review, what to ask before, how text should read. In Claude Code, `/pb-claude-global` writes them to `~/.claude/CLAUDE.md`. Other tools read `AGENTS.md`, and the installer does not write it:

| Tool | Global file |
|------|-------------|
| Codex | `~/.codex/AGENTS.md` |
| Pi | `~/.pi/agent/AGENTS.md` |

Start from the template block in [`/pb-claude-global`](../commands/templates/pb-claude-global.md). Leave out the Model Selection table, the Denied commands rule, the sentence about the PreToolUse hook and the last line. Do not copy your own `~/.claude/CLAUDE.md`: this file goes to the model's provider in every session.

So does every file the model opens, and nothing in the playbook limits what Pi can read. For that, run it in a container or as a separate user.

---

## What Stays Claude Code Only

- The commands in `commands/templates/` that generate `CLAUDE.md` files
- The automated workflow in the `pb-threat-hunt` skill; other tools get the command of the same name
- The context bar and context warning scripts
