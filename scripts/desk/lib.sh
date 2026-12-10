# Sourced by sync.sh and check.sh: the one ALLOWLIST parser. Bash 3.2: no mapfile, no assoc arrays.
# Line: path<TAB>reason. "# excluded:<TAB>path<TAB>reason" records a path deliberately not tracked.
# "# sub:<TAB>dir" names the mirror dir and "# src:<TAB>path" the live source (~/, absolute, or relative
# to the desk), once each: the desk's data, so bin/ is the same in every desk.

# Never tracked, whatever the list says. Names only; content is gitleaks' job. The private-notes
# rule matches paths under todos/ only, never the bare word, so a file that merely names it still syncs.
NEVER_RE='(\.jsonl$|\.env(rc)?($|[._/-])|credentials|(^|/)[.a-z_]*history(\.[a-z]+)?$|\.mcp\.json$|\.claude\.json$|id_(rsa|dsa|ecdsa|ed25519)|\.pem$|\.key$|\.p12$|\.pfx$|(^|/)\.netrc$|(^|/)\.pgpass$|(^|/)\.npmrc$|(^|/)\.gitleaks|(^|/)todos/\.?scratch-?pad|(^|/)todos/[^/]*\.local(/|$)|(^|/)settings\.local\.json$|\.log$)'

never_hit() { # never_hit <path>: rc 0 when the name is on the never-list
    local rc=1
    shopt -s nocasematch
    [[ "$1" =~ $NEVER_RE ]] && rc=0
    shopt -u nocasematch
    return $rc
}

bad_shape() { # bad_shape <path>: prints why and rc 0 when the path is malformed
    local p="$1" c rest
    [[ -n "$p" ]] || { echo "empty path"; return 0; }
    # Whitelist, so globs, spaces, quotes and a stray CR all fail here.
    [[ "$p" =~ ^[A-Za-z0-9._/-]+$ ]] || { echo "characters outside [A-Za-z0-9._/-]"; return 0; }
    rest="$p/"
    while [[ -n "$rest" ]]; do
        c="${rest%%/*}"
        rest="${rest#*/}"
        case "$c" in
            "") echo "empty component (leading, trailing or doubled /)"; return 0 ;;
            .|..) echo "'$c' component"; return 0 ;;
            [.][gG][iI][tT]) echo "'.git' component"; return 0 ;;
        esac
    done
    return 1
}

resolve() { # resolve <path>: physical absolute path; the parent must exist
    if [[ -d "$1" ]]; then (cd "$1" && pwd -P)
    else printf '%s/%s\n' "$(cd "$(dirname "$1")" && pwd -P)" "$(basename "$1")"
    fi
}

# parse_allowlist <file> <desk> [live]: fills SUB, ALLOW_PATHS, ALLOW_REASONS, EXCLUDED_PATHS; rc 2 on any
# bad line. With "live" it also resolves SRC and refuses an entry that is the desk or an ancestor of it;
# without, it needs no live config, so it runs on a fresh clone.
parse_allowlist() {
    local file="$1" mode="${3:-}" desk n=0 nsub=0 nsrc=0 srcraw="" line kind path reason i j a b err=0 why live
    [[ -z "$mode" || "$mode" == live ]] || { echo "parse_allowlist: bad mode '$mode'" >&2; return 2; }
    desk="$(cd "$2" && pwd -P)"
    SUB=""; SRC=""; ALLOW_PATHS=(); ALLOW_REASONS=(); EXCLUDED_PATHS=()
    local all=()
    while IFS= read -r line || [[ -n "$line" ]]; do
        n=$((n + 1))
        kind=allow
        case "$line" in
            "# excluded:"$'\t'*) kind=excluded; line="${line#\# excluded:$'\t'}" ;;
            "# sub:"$'\t'*) SUB="${line#\# sub:$'\t'}"; nsub=$((nsub + 1)); continue ;;
            "# src:"$'\t'*) srcraw="${line#\# src:$'\t'}"; nsrc=$((nsrc + 1)); continue ;;
            ""|\#*) continue ;;
        esac
        path="${line%%$'\t'*}"
        reason=""
        [[ "$line" == *$'\t'* ]] && reason="${line#*$'\t'}"
        if [[ -z "${reason//[[:space:]]/}" ]]; then
            echo "ALLOWLIST:$n: $path has no reason" >&2; err=1; continue
        fi
        if why="$(bad_shape "$path")"; then
            echo "ALLOWLIST:$n: $path: $why" >&2; err=1; continue
        fi
        if [[ $kind == allow && "${path##*/}" == *.fragment.* ]]; then
            echo "ALLOWLIST:$n: $path: a .fragment. file needs a '# filter:' line" >&2; err=1; continue
        fi
        all+=("$path")
        if [[ $kind == allow ]]; then
            ALLOW_PATHS+=("$path"); ALLOW_REASONS+=("$reason")
        else
            EXCLUDED_PATHS+=("$path")
        fi
    done < "$file"
    # Duplicates and nesting, across listed and excluded alike. cp -R of a dir plus a listed child nests it.
    i=0
    while [[ $i -lt ${#all[@]} ]]; do
        a="${all[$i]}"; j=$((i + 1))
        while [[ $j -lt ${#all[@]} ]]; do
            b="${all[$j]}"
            if [[ "$a" == "$b" ]]; then echo "ALLOWLIST: duplicate $a" >&2; err=1
            elif [[ "$b" == "$a"/* || "$a" == "$b"/* ]]; then echo "ALLOWLIST: $a and $b nest" >&2; err=1
            fi
            j=$((j + 1))
        done
        i=$((i + 1))
    done
    if [[ $nsub -ne 1 ]]; then echo "ALLOWLIST: need exactly one '# sub:' line, found $nsub" >&2; err=1
    elif [[ "$SUB" == */* ]] || bad_shape "$SUB" >/dev/null; then echo "ALLOWLIST: bad mirror dir '$SUB'" >&2; err=1
    fi
    if [[ $nsrc -ne 1 ]]; then echo "ALLOWLIST: need exactly one '# src:' line, found $nsrc" >&2; err=1
    elif [[ -z "$srcraw" ]]; then echo "ALLOWLIST: '# src:' is empty" >&2; err=1
    fi
    [[ $err -eq 0 ]] || return 2
    [[ ${#ALLOW_PATHS[@]} -gt 0 ]] || { echo "ALLOWLIST: no entries" >&2; return 2; }
    [[ "$mode" == live ]] || return 0
    case "$srcraw" in
        "~/"*) SRC="$HOME/${srcraw#\~/}" ;;
        /*) SRC="$srcraw" ;;
        *) SRC="$desk/$srcraw" ;;
    esac
    [[ -d "$SRC" ]] || { echo "ALLOWLIST: source $SRC is not a directory" >&2; return 2; }
    SRC="$(cd "$SRC" && pwd -P)"
    [[ "$desk/" != "${SRC%/}/"* && "${SRC%/}/" != "$desk/"* ]] ||
        { echo "ALLOWLIST: source $SRC overlaps the desk itself ($desk)" >&2; return 2; }
    for path in "${ALLOW_PATHS[@]}"; do
        [[ -e "$SRC/$path" ]] || continue
        live="$(resolve "$SRC/$path")"
        if [[ "$desk" == "$live" || "$desk" == "$live"/* || "$live" == "$desk"/* ]]; then
            echo "ALLOWLIST: $path overlaps the desk itself ($desk)" >&2; err=1
        fi
    done
    [[ $err -eq 0 ]] || return 2
}

# The desk's own files; anything else outside $SUB/<listed path> fails.
OWN=(ALLOWLIST README.md .gitignore bin/lib.sh bin/sync.sh bin/check.sh bin/drill.sh .githooks/pre-push)

covered() { # covered <repo path>: rc 0 when it is an own file or under $SUB/<listed path>
    local f="$1" x
    for x in "${OWN[@]}"; do [[ "$f" == "$x" ]] && return 0; done
    for x in "${ALLOW_PATHS[@]}"; do [[ "$f" == "$SUB/$x" || "$f" == "$SUB/$x"/* ]] && return 0; done
    return 1
}

range_hits() { # range_hits <range>: each path added or changed in <range> through the name, list and mode rules
    local meta path mode rc=0 e skip
    while IFS= read -r -d '' meta && IFS= read -r -d '' path; do
        [[ "${meta##* }" == D ]] && continue
        # A path moved to '# excluded:' can still appear in unpushed commits from when it was
        # listed; skip it like a deletion, or the push that moves its line fails as not covered.
        skip=0
        for e in ${EXCLUDED_PATHS[@]+"${EXCLUDED_PATHS[@]}"}; do
            [[ "$path" == "$SUB/$e" || "$path" == "$SUB/$e"/* ]] && { skip=1; break; }
        done
        [[ $skip -eq 1 ]] && continue
        mode="${meta#:* }"; mode="${mode%% *}"
        if never_hit "$path"; then echo "never-list (pushed): $path" >&2; rc=1; fi
        if ! covered "$path"; then echo "not on ALLOWLIST (pushed): $path" >&2; rc=1; fi
        case "$mode" in 120000|160000) echo "link or gitlink (pushed): $path" >&2; rc=1 ;; esac
    done < <(git log --raw --no-renames -z --format= "$1")
    return $rc
}
