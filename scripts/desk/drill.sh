#!/usr/bin/env bash
# Offline drill: plant one fault per guard in a scratch copy of this desk and confirm each is refused
# with its rc and message. The desk itself is never written. rc 1 names each item that was not refused;
# the items a script cannot run offline are printed last.
set -uo pipefail
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR

root="$(cd "$(dirname "$0")/.." && pwd -P)"
. "$root/bin/lib.sh"
parse_allowlist "$root/ALLOWLIST" "$root" || exit 2
# A .git file or symlink names the real index, so a copy of it would write there.
[[ -d "$root/.git" && ! -L "$root/.git" ]] || { echo "drill: $root/.git is not a real directory; run the drill in a full clone" >&2; exit 3; }

scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
failed=0 n=0 copy=""

g() { git -c user.name=drill -c user.email=drill@example.invalid -c commit.gpgsign=false "$@"; }

fresh() { # fresh: a new copy of the desk in $copy; a nested one sits in a scratch parent that ignores todos/
    n=$((n + 1))
    if [[ "$LAYOUT" == nested ]]; then
        local proj="$scratch/$n/proj"
        mkdir -p "$proj/todos"
        g init -q "$proj" && printf 'todos/\n' > "$proj/.gitignore" &&
            g -C "$proj" add .gitignore && g -C "$proj" commit -q -m drill || exit 3
        copy="$proj/todos/${root##*/}"
    else
        mkdir -p "$scratch/$n"
        copy="$scratch/$n/${root##*/}"
    fi
    cp -Rp "$root" "$copy" || exit 3
}

expect() { # expect <item> <rc> <message> <command...>: run in $copy; the rc and message must both match
    local item="$1" want="$2" msg="$3" out rc
    shift 3
    out="$(cd "$copy" && "$@" 2>&1)"; rc=$?
    if [[ $rc -eq $want && "$out" == *"$msg"* ]]; then
        echo "ok    $item"
    else
        echo "FAIL  $item: want rc $want and '$msg', got rc $rc"
        printf '%s\n' "$out" | sed 's/^/      /'
        failed=1
    fi
}

fresh; expect "a clean copy passes check.sh" 0 "" bin/check.sh
fresh; : > "$copy/drill-stray"
expect "an untracked file" 1 "not on ALLOWLIST (untracked): drill-stray" bin/check.sh
fresh; printf 'drill*bad\tdrill\n' >> "$copy/ALLOWLIST"
expect "a malformed ALLOWLIST line" 2 "drill*bad: characters outside" bin/check.sh
fresh; : > "$copy/.env"; g -C "$copy" add -f -- .env
expect "a never-list name" 1 "never-list (tracked): .env" bin/check.sh
fresh; ln -s ALLOWLIST "$copy/drill-link"
expect "a symlink" 1 "symlink (untracked): drill-link" bin/check.sh
fresh; g -C "$copy" update-index --add --cacheinfo "160000,e69de29bb2d1d6434b8b29ae775ad8c2e48c5391,drill-gitlink"
expect "a gitlink" 1 "link or gitlink in the index: drill-gitlink" bin/check.sh
if [[ "$LAYOUT" == nested ]]; then
    fresh; expect "sync.sh refuses a nested desk" 2 "nested desk: edited in place" bin/sync.sh
else
    mkdir -p "$scratch/src"
    # One canary for each scan in sync.sh, made here so no file holds one: a rule that needs the .tf name,
    # which only leaks dir reads (nine characters: too short for the generic rule, which needs no name), and
    # a token in a type leaks dir skips.
    word() { LC_ALL=C tr -dc 'A-Za-z0-9' < /dev/urandom | head -c "$1"; }
    printf 'password = "%s"\n' "$(word 9)" > "$scratch/src/drill.tf"
    printf 'GITHUB_TOKEN=ghp_%s\n' "$(word 36)" > "$scratch/src/drill.svg"
    for f in drill.tf drill.svg; do
        fresh
        printf '# sub:\t%s\n# src:\t%s\n%s\tdrill canary\n' "$SUB" "$scratch/src" "$f" > "$copy/ALLOWLIST"
        expect "a secret in $f through sync.sh" 1 "leaks found: " bin/sync.sh
        [[ ! -e "$copy/$SUB/$f" ]] || { echo "FAIL  a secret in $f through sync.sh: it landed in $SUB/"; failed=1; }
    done
fi

hooks="$(git -C "$root" config core.hooksPath || true)"
if [[ "$hooks" == .githooks && -x "$root/.githooks/pre-push" ]]; then
    echo "ok    pre-push is wired (core.hooksPath .githooks, executable)"
else
    echo "FAIL  pre-push is not wired: core.hooksPath '${hooks:-unset}', .githooks/pre-push must be executable"
    failed=1
fi

cat <<'EOF'

By hand:
  1. Restore: clone the remote under a scratch HOME (h="$(mktemp -d)"; HOME="$h" git clone <remote>
     "$h/d"; a nested desk goes to todos/<name> of a scratch git project in "$h" whose tracked
     .gitignore ignores todos/), read it, scripts and hooks included, before running its
     bin/check.sh (rc 0); compare the listed paths with the live ones, then remove "$h".
  2. Who can read the remote: pre-push checks visibility, forks, deploy keys and collaborators.
     Org members and installed GitHub Apps with access to the repo are not checked: review them on
     GitHub.
EOF
exit $failed
