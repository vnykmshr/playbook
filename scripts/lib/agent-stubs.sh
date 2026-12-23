#!/bin/bash
# Sourced by install.sh and uninstall.sh: skill stubs for tools that read ~/.agents/skills.
#
# A stub is <skills dir>/pb-x/SKILL.md, a generated file that names the command file by
# absolute path. Never copy the command text into it: Codex passes on only the first 8,000
# bytes of a skill started by name. Never link SKILL.md: Codex ignores a linked one.
# The path line is also the ownership marker: change its wording and installed stubs
# stop being recognised.

AGENT_SKILLS_DIR="$HOME/.agents/skills"
STUB_MARK='Playbook command file: '

# Prints the command path a stub names; false when <dir> is not a stub. A link, a folder
# without the marker, or a marker naming another command belongs to someone else.
stub_source() {
    local dir="$1" src
    [ ! -L "$dir" ] && [ ! -L "$dir/SKILL.md" ] && [ -f "$dir/SKILL.md" ] || return 1
    src=$(sed -n "s|^$STUB_MARK||p" "$dir/SKILL.md")
    case "$src" in
        /*/commands/*/"$(basename "$dir").md") printf '%s\n' "$src" ;;
        *) return 1 ;;
    esac
}

# True when the command path $1 is in the commands dir $2 (physical path).
stub_from_repo() {
    local up
    up=$(cd "$(dirname "$(dirname "$1")")" 2>/dev/null && pwd -P) || return 1
    [ "$up" = "$2" ]
}

# write_stub <command file> <stub dir>: replaced by rename, so a planted link is not written through.
write_stub() {
    local src="$1" dir="$2" name title tmp
    name=$(basename "$src" .md)
    title=$(awk '/^title: /{sub(/^title: /, ""); print; exit}' "$src")
    if [ -z "$title" ]; then
        echo "  ✗ Failed: $name (no title in its front matter)"
        return 1
    fi
    mkdir -p "$dir"
    tmp=$(mktemp "$dir/.SKILL.XXXXXX")
    cat > "$tmp" <<STUB
---
name: $name
description: $title
---

$STUB_MARK$src

Read that file in full, then follow it. Words after the command name are its arguments. In it, \`/pb-y\` means the skill \`pb-y\` in this same skills folder. If the file is missing, say the playbook moved and \`scripts/install.sh --target agents\` must be re-run, then stop.
STUB
    chmod 644 "$tmp"
    mv -f "$tmp" "$dir/SKILL.md"
}

# Removes the stub, and its folder unless the user keeps files there.
remove_stub() {
    rm -f "$1/SKILL.md"
    rmdir "$1" 2>/dev/null || echo "  ⚠ Kept: $1 (it holds other files)"
}

# install_agent_stubs <commands dir>
install_agent_stubs() {
    local commands="$1" file name dir src written=0 skipped=0 pruned=0
    mkdir -p "$AGENT_SKILLS_DIR"
    while IFS= read -r file; do
        name=$(basename "$file" .md)
        dir="$AGENT_SKILLS_DIR/$name"
        if { [ -e "$dir" ] || [ -L "$dir" ]; } && ! stub_source "$dir" >/dev/null; then
            echo "  ⚠ Skipped: $dir (not made by this installer; move it aside to install)"
            skipped=$((skipped + 1))
            continue
        fi
        write_stub "$file" "$dir"
        written=$((written + 1))
    done < <(find "$commands" -name "*.md" -type f | sort)

    for dir in "$AGENT_SKILLS_DIR"/*; do
        src=$(stub_source "$dir") || continue
        [ -f "$src" ] && continue
        remove_stub "$dir"
        echo "  ✗ Pruned: $(basename "$dir") (its command file is gone)"
        pruned=$((pruned + 1))
    done

    echo "Installation Summary:"
    echo "  Written: $written"
    echo "  Pruned:  $pruned"
    echo "  Skipped: $skipped"
}

# uninstall_agent_stubs <commands dir, physical>: this repo's stubs, and any whose command
# file is gone (a moved repo leaves those). Sets agent_removed.
uninstall_agent_stubs() {
    local dir src
    agent_removed=0
    for dir in "$AGENT_SKILLS_DIR"/*; do
        src=$(stub_source "$dir") || continue
        if [ ! -f "$src" ] || stub_from_repo "$src" "$1"; then
            remove_stub "$dir"
            agent_removed=$((agent_removed + 1))
        fi
    done
}

# has_agent_stubs <commands dir, physical>: true when this repo has a stub installed.
has_agent_stubs() {
    local dir src
    for dir in "$AGENT_SKILLS_DIR"/*; do
        src=$(stub_source "$dir") || continue
        stub_from_repo "$src" "$1" && return 0
    done
    return 1
}
