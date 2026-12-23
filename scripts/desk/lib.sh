# shellcheck shell=bash
# Sourced by sync.sh, check.sh, drill.sh and pre-push: the one ALLOWLIST parser. Bash 3.2: no mapfile, no assoc arrays.
# Line: path<TAB>reason. "# excluded:<TAB>path<TAB>reason" records a path deliberately not tracked.
# "# sub:<TAB>dir" names the mirror dir and "# src:<TAB>path" the live source (~/, absolute, or relative
# to the desk), once each: the desk's data, so bin/ is the same in every desk.
# "# filter:<TAB>live path<TAB>name" stores the named filter's output of a live file as the listed
# <stem>.fragment.<ext>; the filters are defined here, so ALLOWLIST stays data and runs no code.
# "# watch:<TAB>glob" names live dirs that sync reports when neither listed nor excluded; '*' only as a
# whole component. "# layout:<TAB>nested" marks a desk edited in place under a parent project's ignored
# todos/: no sub, src, filter or watch, and each listed path is a top-level entry of the desk.

# Never tracked, whatever the list says. Names only; content is gitleaks' job. The private-notes
# rule matches paths under todos/ only, never the bare word, so a file that merely names it still syncs.
NEVER_RE='(\.jsonl$|\.env(rc)?($|[._/-])|credentials|(^|/)[.a-z_]*history(\.[a-z]+)?$|\.mcp\.json$|\.claude\.json$|id_(rsa|dsa|ecdsa|ed25519)|\.(pem|key|p12|pfx|ppk|jks|keystore|ovpn)$|(^|/)\.netrc$|(^|/)\.pgpass$|(^|/)\.npmrc$|(^|/)\.gitleaks|(^|/)todos/\.?scratch-?pad|(^|/)todos/[^/]*\.local(/|$)|(^|/)settings\.local\.json$|\.log$)'

# gitleaks on its built-in rules: $GITLEAKS_CONFIG would win over $GITLEAKS_CONFIG_TOML, which wins over a
# .gitleaks.toml in the scanned dir. A .gitleaksignore at the root it scans is read whatever the flags, so
# check.sh refuses one.
leaks() { # leaks <gitleaks args...>
    env -u GITLEAKS_CONFIG GITLEAKS_CONFIG_TOML=$'[extend]\nuseDefault = true' \
        gitleaks "$@" --no-banner --redact --ignore-gitleaks-allow
}

# leaks_all <names command>: gitleaks over raw bytes on stdin, after the NUL-separated names the command
# prints. leaks dir and leaks git skip files by type (.svg, .pdf, lock files) and never read a name; a rule
# that needs a file name fires only there. Until it has read a newline, gitleaks also skips a whole stream
# that looks like a PDF, an archive or a disk image, by marks up to 32 KB deep: so a newline first, then a
# blank run deeper than that. Most rules need a space, a quote or a line end after a token, and a token can
# hold any mark that may follow one: so a name goes in whole, then cut before each byte that is no letter or
# digit, from the end. Each cut also goes in without its dirs, for a rule that takes no / before a token. A
# blank line ends each: gitleaks can cut a long input there, not in a name.
leaks_all() {
    { printf '\n%40000s\n\n' '' && "$@" | LC_ALL=C tr '\0' '\n' |
        LC_ALL=C sed -n -e ':a' -e p -e h -e 's|.*/||p' -e 's/.*//p' -e g \
            -e '/[^A-Za-z0-9]/!d' -e 's/[^A-Za-z0-9][A-Za-z0-9]*$//' -e ba &&
        LC_ALL=C tr '\0' '\n'; } | leaks stdin
}

own_top() { # own_top <name>: rc 0 when it names a top-level entry of the desk's own, in any case (macOS folds case)
    local rc=1
    shopt -s nocasematch
    [[ " ALLOWLIST README.md .gitignore bin .githooks " == *" $1 "* ]] && rc=0
    shopt -u nocasematch
    return $rc
}

never_hit() { # never_hit <path>: rc 0 when the name is on the never-list
    local rc=1 LC_ALL=C   # in a UTF-8 locale =~ matches no path that holds an invalid byte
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

FILTERS=(claude-settings)

run_filter() { # run_filter <name> <live file>: the stored form on stdout, non-zero rc when the file lacks a key
    case "$1" in
        claude-settings)
            # Keys that grant nothing, so a restore brings back no allow rule, plugin or env.
            # A missing or mistyped key is an error (jq rc 5), never a silent null.
            jq 'if (.permissions.deny|type) != "array" or (.hooks|type) != "object"
                then error("lacks a required key: permissions.deny (array), hooks (object)")
                elif (has("statusLine") and (.statusLine|type) != "object")
                    or (has("attribution") and (.attribution|type) != "object")
                then error("statusLine or attribution is not an object")
                else {permissions: {deny: .permissions.deny}, hooks}
                    + (if has("statusLine") then {statusLine} else {} end)
                    + (if has("attribution") then {attribution} else {} end) end' "$2" ;;
        *) echo "unknown filter '$1'" >&2; return 2 ;;
    esac
}

fragment_of() { # fragment_of <live path>: <stem>.fragment.<ext>, or rc 1 when the name has no extension
    local dir="" base="${1##*/}"
    [[ "$1" == */* ]] && dir="${1%/*}/"
    [[ "$base" == *.* && -n "${base%.*}" ]] || return 1
    echo "$dir${base%.*}.fragment.${base##*.}"
}

live_of() { # live_of <listed path>: the live path it is copied or filtered from
    local i=0
    while [[ $i -lt ${#FILTER_STORED[@]} ]]; do
        [[ "${FILTER_STORED[$i]}" == "$1" ]] && { echo "${FILTER_LIVE[$i]}"; return 0; }
        i=$((i + 1))
    done
    echo "$1"
}

filter_name() { # filter_name <listed path>: the filter's name, or rc 1 when the path is copied as is
    local i=0
    while [[ $i -lt ${#FILTER_STORED[@]} ]]; do
        [[ "${FILTER_STORED[$i]}" == "$1" ]] && { echo "${FILTER_NAME[$i]}"; return 0; }
        i=$((i + 1))
    done
    return 1
}

# parse_allowlist <file> <desk> [live]: fills LAYOUT, SUB, AT (the prefix of a listed path in the repo),
# ALLOW_PATHS, ALLOW_REASONS, EXCLUDED_PATHS, FILTER_* and WATCH; rc 2 on any bad line. With "live" it
# also resolves SRC and refuses an entry that is the desk or an ancestor of it; without, it needs no
# live config, so it runs on a fresh clone.
parse_allowlist() {
    local file="$1" mode="${3:-}" desk n=0 nsub=0 nsrc=0 srcraw="" line kind path reason i j a b err=0 why live
    [[ -z "$mode" || "$mode" == live ]] || { echo "parse_allowlist: bad mode '$mode'" >&2; return 2; }
    desk="$(cd "$2" && pwd -P)"
    LAYOUT=sibling; SUB=""; AT=""; SRC=""; ALLOW_PATHS=(); ALLOW_REASONS=(); EXCLUDED_PATHS=()
    FILTER_LIVE=(); FILTER_NAME=(); FILTER_STORED=(); WATCH=()
    local all=() name stored f x probe star nlayout=0
    while IFS= read -r line || [[ -n "$line" ]]; do
        n=$((n + 1))
        kind=allow
        case "$line" in
            "# excluded:"$'\t'*) kind=excluded; line="${line#\# excluded:$'\t'}" ;;
            "# sub:"$'\t'*) SUB="${line#\# sub:$'\t'}"; nsub=$((nsub + 1)); continue ;;
            "# src:"$'\t'*) srcraw="${line#\# src:$'\t'}"; nsrc=$((nsrc + 1)); continue ;;
            "# layout:"$'\t'*)
                LAYOUT="${line#\# layout:$'\t'}"; nlayout=$((nlayout + 1))
                [[ "$LAYOUT" == nested ]] || { echo "ALLOWLIST:$n: unknown layout '$LAYOUT'" >&2; err=1; }
                continue ;;
            "# filter:"$'\t'*)
                line="${line#\# filter:$'\t'}"
                path="${line%%$'\t'*}"; name=""
                [[ "$line" == *$'\t'* ]] && name="${line#*$'\t'}"
                if why="$(bad_shape "$path")"; then echo "ALLOWLIST:$n: filter $path: $why" >&2; err=1; continue; fi
                f=0
                for x in "${FILTERS[@]}"; do [[ "$x" == "$name" ]] && f=1; done
                [[ $f -eq 1 ]] || { echo "ALLOWLIST:$n: filter $path: unknown filter '$name'" >&2; err=1; continue; }
                stored="$(fragment_of "$path")" ||
                    { echo "ALLOWLIST:$n: filter $path: the name needs an extension" >&2; err=1; continue; }
                for x in ${FILTER_LIVE[@]+"${FILTER_LIVE[@]}"}; do
                    [[ "$x" == "$path" ]] && { echo "ALLOWLIST:$n: second '# filter:' for $path" >&2; err=1; continue 2; }
                done
                FILTER_LIVE+=("$path"); FILTER_NAME+=("$name"); FILTER_STORED+=("$stored")
                continue ;;
            "# watch:"$'\t'*)
                path="${line#\# watch:$'\t'}"
                probe="/$path/"; star="/*/"
                while [[ "$probe" == *"$star"* ]]; do probe="${probe/"$star"//x/}"; done
                probe="${probe#/}"
                if why="$(bad_shape "${probe%/}")"; then echo "ALLOWLIST:$n: watch $path: $why" >&2; err=1; continue; fi
                WATCH+=("$path")
                continue ;;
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
    # A filter binds to its listed fragment, and nothing else may copy the live file whole.
    for path in ${ALLOW_PATHS[@]+"${ALLOW_PATHS[@]}"}; do
        [[ "${path##*/}" == *.fragment.* ]] && ! filter_name "$path" >/dev/null &&
            { echo "ALLOWLIST: $path: a .fragment. file needs a '# filter:' line" >&2; err=1; }
        for x in ${FILTER_LIVE[@]+"${FILTER_LIVE[@]}"}; do
            [[ "$x" == "$path" || "$x" == "$path"/* ]] &&
                { echo "ALLOWLIST: $path copies $x whole, which a '# filter:' line stores filtered" >&2; err=1; }
        done
    done
    i=0
    while [[ $i -lt ${#FILTER_STORED[@]} ]]; do
        f=0
        for path in ${ALLOW_PATHS[@]+"${ALLOW_PATHS[@]}"}; do [[ "$path" == "${FILTER_STORED[$i]}" ]] && f=1; done
        [[ $f -eq 1 ]] || { echo "ALLOWLIST: '# filter:' for ${FILTER_LIVE[$i]} needs a listed ${FILTER_STORED[$i]}" >&2; err=1; }
        i=$((i + 1))
    done
    [[ $nlayout -le 1 ]] || { echo "ALLOWLIST: more than one '# layout:' line" >&2; err=1; }
    if [[ "$LAYOUT" == nested ]]; then
        [[ $nsub -eq 0 && $nsrc -eq 0 && ${#FILTER_LIVE[@]} -eq 0 && ${#WATCH[@]} -eq 0 ]] ||
            { echo "ALLOWLIST: a nested desk is edited in place: no '# sub:', '# src:', '# filter:' or '# watch:'" >&2; err=1; }
        for path in ${all[@]+"${all[@]}"}; do
            [[ "$path" != */* ]] || { echo "ALLOWLIST: $path: a nested desk lists top-level entries only" >&2; err=1; }
            if own_top "$path"; then echo "ALLOWLIST: $path is the desk's own file" >&2; err=1; fi
        done
    else
        if [[ $nsub -ne 1 ]]; then echo "ALLOWLIST: need exactly one '# sub:' line, found $nsub" >&2; err=1
        elif [[ "$SUB" == */* ]] || bad_shape "$SUB" >/dev/null; then echo "ALLOWLIST: bad mirror dir '$SUB'" >&2; err=1
        elif own_top "$SUB"; then
            echo "ALLOWLIST: mirror dir '$SUB' is the desk's own" >&2; err=1
        fi
        if [[ $nsrc -ne 1 ]]; then echo "ALLOWLIST: need exactly one '# src:' line, found $nsrc" >&2; err=1
        elif [[ -z "$srcraw" ]]; then echo "ALLOWLIST: '# src:' is empty" >&2; err=1
        fi
        AT="$SUB/"
    fi
    [[ $err -eq 0 ]] || return 2
    [[ ${#ALLOW_PATHS[@]} -gt 0 ]] || { echo "ALLOWLIST: no entries" >&2; return 2; }
    [[ "$mode" == live ]] || return 0
    [[ "$LAYOUT" != nested ]] || { echo "nested desk: edited in place, nothing to sync" >&2; return 2; }
    # shellcheck disable=SC2088 # a literal ~/ prefix, matched, not expanded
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
        live="$(live_of "$path")"
        [[ -e "$SRC/$live" ]] || continue
        live="$(resolve "$SRC/$live")"
        if [[ "$desk" == "$live" || "$desk" == "$live"/* || "$live" == "$desk"/* ]]; then
            echo "ALLOWLIST: $path overlaps the desk itself ($desk)" >&2; err=1
        fi
    done
    [[ $err -eq 0 ]] || return 2
}

desk_source() { # desk_source: the playbook's scripts/desk dir these scripts were copied from, or rc 1
    local dir="${PB_DESK_SRC:-}" link="$HOME/.claude/commands/pb-desk.md" target
    if [[ -z "$dir" && -L "$link" ]]; then
        target="$(readlink "$link")"
        [[ "$target" == /* ]] || target="${link%/*}/$target"
        dir="$( unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR
                git -C "${target%/*}" rev-parse --show-toplevel 2>/dev/null )" && dir="$dir/scripts/desk"
    fi
    [[ -n "$dir" && -f "$dir/lib.sh" ]] || return 1
    echo "$dir"
}

# The desk's own files; anything else outside $AT<listed path> fails.
OWN=(ALLOWLIST README.md .gitignore bin/lib.sh bin/sync.sh bin/check.sh bin/drill.sh .githooks/pre-push)

covered() { # covered <repo path>: rc 0 when it is an own file or under $AT<listed path>
    local f="$1" x
    for x in "${OWN[@]}"; do [[ "$f" == "$x" ]] && return 0; done
    for x in "${ALLOW_PATHS[@]}"; do [[ "$f" == "$AT$x" || "$f" == "$AT$x"/* ]] && return 0; done
    return 1
}

# range_hits <tip> <rev-list args>: each path a commit in the range adds or changes, through the name and
# mode rules, the ALLOWLIST of that commit (the tip's, for a commit made before there was one), and a
# record, listed or excluded, in the tip's: a path listed then and moved to '# excluded:' since still
# pushes; one listed and dropped again inside the range does not. Run from the desk root.
range_hits() {
    local tip="$1" c commits meta path mode rc=0 list body x rec tipped=()
    shift
    if ! list="$(git show "$tip:ALLOWLIST" 2>/dev/null)" || ! parse_allowlist /dev/stdin . <<<"$list"; then
        echo "ALLOWLIST missing or malformed at the pushed tip $tip" >&2; return 1
    fi
    for x in "${ALLOW_PATHS[@]}" ${EXCLUDED_PATHS[@]+"${EXCLUDED_PATHS[@]}"}; do tipped+=("$AT$x"); done
    # A failed command substitution in a for list does not trip set -e: the loop would run zero times.
    commits="$(git rev-list --reverse "$@")" ||
        { echo "range_hits: git rev-list $* failed" >&2; return 1; }
    for c in $commits; do
        if git cat-file -e "$c:ALLOWLIST" 2>/dev/null; then
            if ! body="$(git show "$c:ALLOWLIST")" || ! parse_allowlist /dev/stdin . <<<"$body"; then
                echo "ALLOWLIST malformed at $c (pushed)" >&2; rc=1; continue
            fi
        else
            parse_allowlist /dev/stdin . <<<"$list"
        fi
        # A pipe under the caller's pipefail, since < <(...) hides a failed diff-tree. The loop is then a
        # subshell: rc leaves it as its exit status.
        git diff-tree -r --raw -z --no-renames --no-commit-id --root "$c" |
        { while IFS= read -r -d '' meta && IFS= read -r -d '' path; do
            [[ "${meta##* }" == D ]] && continue
            mode="${meta#:* }"; mode="${mode%% *}"
            if never_hit "$path"; then echo "never-list (pushed): $path" >&2; rc=1; fi
            if ! covered "$path"; then
                echo "not on ALLOWLIST (pushed): $path, at ${c:0:12}" >&2; rc=1
            else
                rec=0
                for x in "${OWN[@]}" "${tipped[@]}"; do [[ "$path" == "$x" || "$path" == "$x"/* ]] && { rec=1; break; }; done
                [[ $rec -eq 1 ]] ||
                    { echo "not listed or excluded in the pushed ALLOWLIST (pushed): $path, at ${c:0:12}" >&2; rc=1; }
            fi
            case "$mode" in 120000|160000) echo "link or gitlink (pushed): $path" >&2; rc=1 ;; esac
        done; exit $rc; } || rc=1
    done
    return $rc
}
