#!/bin/bash

# Engineering Playbook Installer
#   install.sh                  Claude Code: links commands, skills and scripts into ~/.claude/
#   install.sh --target agents  Codex, Pi and other tools that read ~/.agents/skills

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(dirname "$SCRIPT_DIR")"
COMMANDS_DIR="$REPO_DIR/commands"
TARGET_DIR="$HOME/.claude/commands"
# shellcheck source-path=SCRIPTDIR source=lib/link-owner.sh
source "$SCRIPT_DIR/lib/link-owner.sh"
# shellcheck source-path=SCRIPTDIR source=lib/agent-stubs.sh
source "$SCRIPT_DIR/lib/agent-stubs.sh"

usage() {
    echo "Usage: install.sh [--target claude|agents]"
    echo "  claude  Claude Code, in ~/.claude (default)"
    echo "  agents  Codex, Pi and other tools that read ~/.agents/skills"
}

target=claude
while [ $# -gt 0 ]; do
    case "$1" in
        --target) target="${2:-}"; shift ;;
        --target=*) target="${1#--target=}" ;;
        -h | --help) usage; exit 0 ;;
        *) echo "Error: unknown option $1" >&2; usage >&2; exit 2 ;;
    esac
    [ $# -eq 0 ] || shift
done
case "$target" in
    claude | agents) ;;
    *) echo "Error: unknown target '$target'" >&2; usage >&2; exit 2 ;;
esac

echo "Engineering Playbook Installer"
echo "=============================="
echo ""

# Validate commands directory exists
if [ ! -d "$COMMANDS_DIR" ]; then
    echo "Error: Commands directory not found at $COMMANDS_DIR"
    exit 1
fi

# Count commands
command_count=$(find "$COMMANDS_DIR" -name "*.md" -type f | wc -l)
if [ "$command_count" -eq 0 ]; then
    echo "Error: No command files (.md) found in $COMMANDS_DIR"
    exit 1
fi

if [ "$target" = agents ]; then
    install_agent_stubs "$COMMANDS_DIR"
    echo ""
    echo "Skills available in: $AGENT_SKILLS_DIR"
    echo "Codex and Pi read this folder. This install adds no push guard:"
    echo "  Pi     asks for nothing by default; add the gate extension (hooks/README.md)"
    echo "  Codex  asks only while its sandbox keeps the network off, and not for commands you allow-listed"
    echo ""
    echo "Quick start:"
    echo "  Codex:  \$pb-preferences --setup      once, then \$pb-start"
    echo "  Pi:     /skill:pb-preferences --setup  once, then /skill:pb-start"
    echo "  Global instructions: docs/using-with-other-tools.md"
    exit 0
fi

# Create target directory if it doesn't exist
mkdir -p "$TARGET_DIR"

echo "Found $command_count commands to install"
echo ""

# Track installation stats
installed=0
replaced=0
failed=0
pruned=0

# Remove links we own whose source is gone. Installing only ever walks the repo,
# so a renamed or retired command orphans its link forever without this.
# Ours = link_owned_by (lib/link-owner.sh). A dangling link pointing anywhere
# else belongs to someone else and stays; a real file is never touched.
prune_orphans() {
    local dir="$1" owner="$2" label="$3" depth="$4" owner_phys link
    [ -d "$dir" ] || return 0
    owner_phys=$(cd "$owner" && pwd -P)
    while IFS= read -r link; do
        if [ -e "$link" ]; then
            continue
        fi
        link_owned_by "$link" "$owner_phys" "$depth" || continue
        rm -rf "$link"
        echo "  ✗ Pruned: $(basename "$link") ($label removed upstream)"
        pruned=$((pruned + 1))
    done < <(find "$dir" -maxdepth 1 -type l)
}

# skip_foreign <link>: says which live link was left alone, and where it points.
skip_foreign() {
    echo "  ⚠ Skipped: $1 (links to $(readlink "$1"), outside this repo; remove the link to install)"
}

other_clone=
commands_phys=$(cd "$COMMANDS_DIR" && pwd -P)

# Find all .md files in commands/ and symlink them
while IFS= read -r file; do
    filename=$(basename "$file")
    target="$TARGET_DIR/$filename"

    # Check if file/symlink already exists
    if [ -e "$target" ] || [ -L "$target" ]; then
        if foreign_link "$target" "$commands_phys" 2; then
            skip_foreign "$target"
            root=$(dirname "$(dirname "$(dirname "$(readlink "$target")")")")
            ! grep -qs "Engineering Playbook Uninstaller" "$root/scripts/uninstall.sh" || other_clone=$root
            failed=$((failed + 1))
            continue
        elif [ -L "$target" ]; then
            echo "  → Replaced: $filename"
            replaced=$((replaced + 1))
        else
            echo "  ⚠ Skipped: $filename (existing file, not symlink)"
            failed=$((failed + 1))
            continue
        fi
        rm -f "$target"
    else
        echo "  ✓ Installed: $filename"
        installed=$((installed + 1))
    fi

    # Create symlink
    if ! ln -s "$file" "$target"; then
        echo "  ✗ Failed: $filename (symlink creation failed)"
        failed=$((failed + 1))
    fi
done < <(find "$COMMANDS_DIR" -name "*.md" -type f | sort)

prune_orphans "$TARGET_DIR" "$COMMANDS_DIR" "command" 2

echo ""
echo "Installation Summary:"
echo "  Installed: $installed"
echo "  Replaced:  $replaced"
echo "  Pruned:    $pruned"
echo "  Failed:    $failed"
if [ -n "$other_clone" ]; then
    echo ""
    echo "Another playbook clone is installed. To switch to this one, run its uninstaller, which may clear ~/.agents/skills too, then this script again for each target you use:"
    printf '  bash %q\n' "$other_clone/scripts/uninstall.sh"
fi
echo ""
echo "Commands available in: $TARGET_DIR"

# --- Skills: executable compound commands with workflows ---
SKILLS_DIR="$REPO_DIR/skills"
SKILLS_TARGET="$HOME/.claude/skills"

if [ -d "$SKILLS_DIR" ]; then
    skill_count=$(find "$SKILLS_DIR" -name "SKILL.md" -type f | wc -l | tr -d ' ')
    echo ""
    echo "Installing $skill_count skill(s)..."

    while IFS= read -r skill_md; do
        skill_name=$(basename "$(dirname "$skill_md")")
        target_dir="$SKILLS_TARGET/$skill_name"

        # Replace our link or a dangling one; a real directory or another's link is never removed
        if foreign_link "$target_dir" "$(cd "$SKILLS_DIR" && pwd -P)" 1; then
            skip_foreign "$target_dir"
            continue
        elif [ -L "$target_dir" ]; then
            rm -f "$target_dir"
        elif [ -e "$target_dir" ]; then
            echo "  ⚠ Skipped: ~/.claude/skills/$skill_name (existing directory, not a link; move it aside to install)"
            continue
        fi

        mkdir -p "$(dirname "$target_dir")"
        ln -sfn "$(dirname "$skill_md")" "$target_dir"
        echo "  ✓ Installed: ~/.claude/skills/$skill_name"
    done < <(find "$SKILLS_DIR" -name "SKILL.md" -type f | sort)

    prune_orphans "$SKILLS_TARGET" "$SKILLS_DIR" "skill" 1

    # Create project-local symlink if running inside the playbook repo
    local_link="$REPO_DIR/.claude/skills"
    if [ -d "$REPO_DIR/.claude" ] && [ ! -e "$local_link" ]; then
        ln -sfn "$SKILLS_DIR" "$local_link"
        echo "  ✓ Linked: .claude/skills → skills/"
    fi
fi

# --- DX Scripts: context bar + context hook ---
SCRIPTS_DIR="$REPO_DIR/scripts"
CLAUDE_HOME="$HOME/.claude"

for script in context-bar.sh check-context.sh; do
    src="$SCRIPTS_DIR/$script"
    dest="$CLAUDE_HOME/$script"
    if [ -f "$src" ]; then
        if [ -e "$dest" ] && [ ! -L "$dest" ]; then
            echo "  ⚠ Skipped: ~/.claude/$script (existing file, not a link; move it aside to install)"
            continue
        elif foreign_link "$dest" "$(cd "$SCRIPTS_DIR" && pwd -P)" 1; then
            skip_foreign "$dest"
            continue
        fi
        ln -sf "$src" "$dest"
        echo "  ✓ Linked: ~/.claude/$script"
    fi
done

# --- External action gate hook: copied, not linked, so a checkout or a moved repo cannot
# change or remove the live gate. Wired in settings.json by hand (hooks/README.md).
hook_src="$REPO_DIR/hooks/external-action-gate.sh"
hook_dest="$CLAUDE_HOME/hooks/external-action-gate.sh"

# True when $1 is byte-identical to a committed version of the hook. Any git failure
# (no git, not a checkout, shallow history) is false, so the copy is kept: set -e is on.
committed_hook() {
    local blob
    blob=$(git -C "$REPO_DIR" hash-object --no-filters "$1" 2>/dev/null) || return 1
    git -C "$REPO_DIR" log --format= --raw --no-abbrev -- hooks/external-action-gate.sh 2>/dev/null \
        | awk '{print $4}' | grep -qx "$blob"
}

if [ -f "$hook_src" ]; then
    mkdir -p "$CLAUDE_HOME/hooks"
    if [ -f "$hook_dest" ] && [ ! -L "$hook_dest" ] && ! cmp -s "$hook_src" "$hook_dest" \
        && ! committed_hook "$hook_dest"; then
        echo "  ⚠ Skipped: ~/.claude/hooks/external-action-gate.sh differs from hooks/ and matches no version in this checkout's history"
        echo "    Compare (< is yours): diff $(printf %q "$hook_dest") $(printf %q "$hook_src")"
        echo "    Keep it if it is newer or edited. To update or replace it, see hooks/README.md"
    else
        # Never leave the path empty: a missing hook can block every Bash command (onFailure).
        cp "$hook_src" "$hook_dest.new"
        [ ! -d "$hook_dest" ] || rm -f "$hook_dest" # mv would move into a linked directory
        mv -f "$hook_dest.new" "$hook_dest"
        echo "  ✓ Copied: ~/.claude/hooks/external-action-gate.sh"
    fi
fi

echo ""
echo "Quick start:"
echo "  /pb-start    - Begin development work"
echo "  /pb-review   - Automatic quality gate"
echo "  /pb-pr       - Create a pull request"
echo "  /pb-release  - Prepare and deploy release"
if has_agent_stubs "$commands_phys"; then
    echo ""
    echo "Also installed in ~/.agents/skills; refresh with: install.sh --target agents"
fi
