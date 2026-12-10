#!/usr/bin/env bash
# Guard the tracked set. Only the desk's own files and $SUB/<listed path> may sit in the index or the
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
while IFS= read -r -d '' f; do
    [[ "${f##*/}" == .DS_Store ]] && continue
    echo "gitignored under $SUB/, so never backed up: $f" >&2; fail=1
done < <(git ls-files -z --others --ignored --exclude-standard -- "$SUB")

while IFS= read -r -d '' e; do
    case "${e%% *}" in
        120000|160000) echo "link or gitlink in the index: ${e#*$'\t'}" >&2; fail=1 ;;
    esac
done < <(git ls-files -s -z)

for x in "${ALLOW_PATHS[@]}"; do
    found=0
    for f in ${files[@]+"${files[@]}"}; do
        [[ "$f" == "$SUB/$x" || "$f" == "$SUB/$x"/* ]] && { found=1; break; }
    done
    [[ $found -eq 1 ]] || { echo "listed but absent from $SUB/: $x" >&2; fail=1; }
done

[[ "$(git config core.hooksPath || true)" == .githooks ]] ||
    echo "warning: core.hooksPath is not .githooks, so pre-push will not run (git config core.hooksPath .githooks)" >&2

exit $fail
