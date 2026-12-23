#!/usr/bin/env bash
# Guard the tracked set. Only the desk's own files and $AT<listed path> may sit in the index or the
# worktree; every listed path is present; nothing on the never-list; no symlinks or gitlinks.
# Needs no live config, so it runs on a fresh clone. rc 1 on a violation, rc 2 on a malformed ALLOWLIST.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
. "$root/bin/lib.sh"
cd "$root"
parse_allowlist ALLOWLIST "$root" || exit 2

fail=0
files=()

inspect() { # inspect <path> <tracked|untracked>
    files+=("$1")
    if never_hit "$1"; then echo "never-list ($2): $1" >&2; fail=1; fi
    if ! covered "$1"; then echo "not on ALLOWLIST ($2): $1" >&2; fail=1; fi
    if [[ -L "$1" ]]; then echo "symlink ($2): $1" >&2; fail=1; fi
    if [[ "$1" == */ ]]; then echo "nested repo ($2): $1" >&2; fail=1; fi
}

while IFS= read -r -d '' f; do inspect "$f" tracked; done < <(git ls-files -z)
while IFS= read -r -d '' f; do inspect "$f" untracked; done < <(git ls-files -z --others --exclude-standard)
where="under $AT"; [[ -n "$AT" ]] || where="in the desk"
while IFS= read -r -d '' f; do
    [[ "${f##*/}" == .DS_Store ]] && continue
    echo "gitignored $where, so never backed up: $f" >&2; fail=1
done < <(git ls-files -z --others --ignored --exclude-standard -- "${SUB:-.}")

# Ignored or not: gitleaks reads a .gitleaksignore at the root it scans whatever its flags; a
# .gitleaks.toml is refused with it.
for x in .gitleaksignore .gitleaks.toml; do
    [[ ! -e "$x" && ! -L "$x" ]] || { echo "gitleaks config in the desk: $x" >&2; fail=1; }
done

while IFS= read -r -d '' e; do
    case "${e%% *}" in
        120000|160000) echo "link or gitlink in the index: ${e#*$'\t'}" >&2; fail=1 ;;
    esac
done < <(git ls-files -s -z)

for x in "${ALLOW_PATHS[@]}"; do
    found=0
    for f in ${files[@]+"${files[@]}"}; do
        [[ ( "$f" == "$AT$x" || "$f" == "$AT$x"/* ) && ( -e "$f" || -L "$f" ) ]] && { found=1; break; }
    done
    [[ $found -eq 1 ]] || { echo "listed but absent from ${AT:-the desk}: $x" >&2; fail=1; }
done

# A nested desk is safe only while the parent project cannot track it: it sits at <parent>/todos/<name>,
# and a .gitignore the parent tracks ignores it (info/exclude and a global excludes file are per clone).
# A hook runs with GIT_DIR and friends set for the desk; the parent's git must not inherit them.
pgit() ( unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR; git -C "$parent" "$@" )
if [[ "$LAYOUT" == nested ]]; then
    here="$(pwd -P)"; name="${here##*/}"; todos="${here%/*}"; parent="${todos%/*}"
    top="$(pgit rev-parse --show-toplevel 2>/dev/null || true)"
    [[ -n "$top" ]] && top="$(cd "$top" && pwd -P)"
    if [[ "${todos##*/}" != todos || "$top" != "$parent" ]]; then
        echo "nested desk: not at <project>/todos/<name> of a git project ($here)" >&2; fail=1
    elif [[ -n "$(pgit ls-files -- "todos/$name")" ]]; then
        echo "nested desk: the parent project tracks files under todos/$name" >&2; fail=1
    else
        rule="$(pgit check-ignore -v -- "todos/$name" || true)"
        from="${rule%%:*}"; pattern="${rule#*:*:}"; pattern="${pattern%%$'\t'*}"
        if [[ -z "$rule" || "$pattern" == '!'* ]]; then
            echo "nested desk: the parent project does not ignore todos/$name" >&2; fail=1
        elif [[ "${from##*/}" != .gitignore ]] || ! pgit ls-files --error-unmatch -- "$from" >/dev/null 2>&1; then
            echo "nested desk: todos/$name is ignored by $from, not by a .gitignore the parent tracks" >&2; fail=1
        fi
    fi
fi

[[ "$(git config core.hooksPath || true)" == .githooks ]] ||
    echo "warning: core.hooksPath is not .githooks, so pre-push will not run (git config core.hooksPath .githooks)" >&2

# Drift from the playbook's copy is a warning: a desk restores from a fresh clone with no playbook.
# The source is compared, never sourced or run.
if src="$(desk_source)"; then
    for x in "$src"/*.sh "$src"/pre-push; do
        [[ -f "$x" ]] || continue
        mine="bin/${x##*/}"; [[ "${x##*/}" == pre-push ]] && mine=.githooks/pre-push
        cmp -s "$x" "$mine" || echo "drift: $mine differs from $x" >&2
    done
else
    echo "drift not checked: no playbook source (set PB_DESK_SRC to its scripts/desk)" >&2
fi

exit $fail
