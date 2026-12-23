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

# The commands Pi lists for the model in every session. The other stubs carry
# disable-model-invocation, so Pi loads them but starts them by name only. Codex ignores it.
CORE="pb-start pb-resume pb-pause pb-plan pb-debug pb-review pb-review-code pb-security
pb-commit pb-pr pb-preflight pb-release pb-incident pb-forge pb-settle pb-huddle pb-handoff
pb-handcraft pb-voice pb-doctor pb-greenfield"

is_core() {
    local core
    for core in $CORE; do
        [ "$core" != "$1" ] || return 0
    done
    return 1
}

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

# True when the command file $1 is gone and its stub may go: the file was in the commands dir
# $2, or its whole clone is gone (moved). A live clone's stub is left to that clone.
stub_is_stale() {
    [ ! -f "$1" ] || return 1
    [ ! -d "$(dirname "$(dirname "$1")")" ] || stub_from_repo "$1" "$2"
}

# True when <dir> is someone else's: a link, a file, or a folder whose SKILL.md is not a stub.
# A folder without SKILL.md is free: an interrupted run, or files the user keeps beside a stub.
stub_dir_taken() {
    [ ! -L "$1" ] || return 0
    [ -e "$1" ] || return 1
    [ -d "$1" ] || return 0
    [ -e "$1/SKILL.md" ] || [ -L "$1/SKILL.md" ] || return 1
    ! stub_source "$1" >/dev/null
}

# front_field <command file> <key>: the value as written, from the front matter only.
front_field() {
    awk -v key="$2: " 'NR == 1 { if (!/^---[ \t\r]*$/) exit; next }
        /^---[ \t\r]*$/ { exit }
        index($0, key) == 1 { print substr($0, length(key) + 1); exit }' "$1"
}

# write_stub <command file> <stub dir>: replaced by rename, so a planted link is not written through.
write_stub() {
    local src="$1" dir="$2" name text hide tmp
    name=$(basename "$src" .md)
    text=$(front_field "$src" summary)
    [ -n "$text" ] || text=$(front_field "$src" title)
    [ -n "$text" ] || text=$name
    hide=$'\ndisable-model-invocation: true'
    ! is_core "$name" || hide=
    mkdir -p "$dir"
    tmp=$(mktemp "$dir/.SKILL.XXXXXX")
    cat > "$tmp" <<STUB
---
name: $name
description: $text$hide
---

$STUB_MARK$src

Read that file in full, then follow it. Words after the command name are its arguments. In it, \`/pb-y\` means the skill \`pb-y\` in this same skills folder. Where it names \`~/.claude/CLAUDE.md\`, it means your own global instructions, which are already in your context if you have any: do not open a file for them. If you have none, carry on, but ask the user before any push, publish or other action that leaves this machine. If the command file is missing, say the playbook moved and \`scripts/install.sh --target agents\` must be re-run, then stop.
STUB
    chmod 644 "$tmp"
    mv -f "$tmp" "$dir/SKILL.md"
}

# Removes the stub, and its folder unless the user keeps files there.
remove_stub() {
    rm -f "$1/SKILL.md" "$1"/.SKILL.??????
    rmdir "$1" 2>/dev/null || echo "  ⚠ Kept: $1 (it holds other files)"
}

# install_agent_stubs <commands dir>
install_agent_stubs() {
    local commands="$1" phys file name dir src written=0 listed=0 skipped=0 pruned=0
    phys=$(cd "$commands" && pwd -P)
    mkdir -p "$AGENT_SKILLS_DIR"
    while IFS= read -r file; do
        name=$(basename "$file" .md)
        dir="$AGENT_SKILLS_DIR/$name"
        if stub_dir_taken "$dir"; then
            echo "  ⚠ Skipped: $dir (not made by this installer; move it aside to install)"
            skipped=$((skipped + 1))
            continue
        fi
        write_stub "$file" "$dir"
        written=$((written + 1))
        ! is_core "$name" || listed=$((listed + 1))
    done < <(find "$commands" -name "*.md" -type f | sort)

    for dir in "$AGENT_SKILLS_DIR"/*; do
        src=$(stub_source "$dir") || continue
        stub_is_stale "$src" "$phys" || continue
        remove_stub "$dir"
        echo "  ✗ Pruned: $(basename "$dir") (its command file is gone)"
        pruned=$((pruned + 1))
    done

    echo "Installation Summary:"
    echo "  Written: $written"
    echo "  Pruned:  $pruned"
    echo "  Skipped: $skipped"
    echo "Pi lists $listed of the $written for the model; the rest start with /skill:pb-x."
    echo "Index: $(dirname "$phys")/docs/command-index.md"
}

# uninstall_agent_stubs <commands dir, physical>: this repo's stubs, and those of a
# clone that is gone. Sets agent_removed.
uninstall_agent_stubs() {
    local dir src
    agent_removed=0
    for dir in "$AGENT_SKILLS_DIR"/*; do
        src=$(stub_source "$dir") || continue
        if stub_from_repo "$src" "$1" || stub_is_stale "$src" "$1"; then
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
