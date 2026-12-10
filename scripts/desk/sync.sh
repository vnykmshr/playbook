#!/usr/bin/env bash
# Copy exactly the ALLOWLIST paths from the live source into $SUB/; a nested desk has no source and is
# refused. The live file is the source: unlisted paths and any edit made under $SUB/ are overwritten,
# and a file deleted live is deleted here, so read the D lines before committing. Every check runs on
# the stage before it lands.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
. "$root/bin/lib.sh"

command -v gitleaks >/dev/null || { echo "gitleaks not installed: do not commit until it runs" >&2; exit 3; }
parse_allowlist "$root/ALLOWLIST" "$root" live || exit 2
src="$SRC"

stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT

missing=0
for path in "${ALLOW_PATHS[@]}"; do
    live="$(live_of "$path")"
    if [[ ! -e "$src/$live" ]]; then
        echo "missing in $src: $live" >&2
        missing=1
        continue
    fi
    mkdir -p "$stage/$(dirname "$path")"
    if name="$(filter_name "$path")"; then
        run_filter "$name" "$src/$live" > "$stage/$path" || { echo "filter $name: $src/$live refused" >&2; exit 5; }
    else
        cp -Rp "$src/$path" "$stage/$path"
    fi
done
[[ $missing -eq 0 ]] || exit 1

find "$stage" -name .DS_Store -delete
links="$(find "$stage" -type l)"
if [[ -n "$links" ]]; then
    printf 'symlink in a listed path; copy its target or drop it:\n%s\n' "$links" >&2
    exit 2
fi
gits="$(find "$stage" -iname .git)"
if [[ -n "$gits" ]]; then
    printf 'git dir in a listed path (gitleaks skips it; git stores a gitlink):\n%s\n' "$gits" >&2
    exit 2
fi
hit=0
while IFS= read -r -d '' f; do
    f="${f#"$stage"/}"
    if never_hit "$f"; then echo "never-list: $f" >&2; hit=1; fi
done < <(find "$stage" -type f -print0)
[[ $hit -eq 0 ]] || exit 1
gitleaks dir "$stage" --no-banner --redact

[[ ! -L "$root/$SUB" ]] || { echo "$root/$SUB is a symlink; refusing to rsync --delete through it" >&2; exit 2; }
mkdir -p "$root/$SUB"
rsync -a --delete "$stage/" "$root/$SUB/"
"$root/bin/check.sh"

# Report, never add: a non-empty dir a '# watch:' glob matches, not under a listed or excluded path.
shopt -s nullglob
for glob in ${WATCH[@]+"${WATCH[@]}"}; do
    for d in "$src"/$glob; do
        [[ -d "$d" && ! -L "$d" && -n "$(ls -A "$d")" ]] || continue
        p="${d#"$src"/}"
        known=0
        for e in "${ALLOW_PATHS[@]}" ${EXCLUDED_PATHS[@]+"${EXCLUDED_PATHS[@]}"}; do
            [[ "$p" == "$e" || "$p" == "$e"/* ]] && { known=1; break; }
        done
        [[ $known -eq 1 ]] || echo "not on ALLOWLIST: $p (vet it and list it, or add a '# excluded:' line)" >&2
    done
done
shopt -u nullglob

git -C "$root" diff --shortstat
git -C "$root" status --short
