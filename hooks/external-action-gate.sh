#!/bin/bash
# External Action Gate -- PreToolUse hook on Bash.
# A match prints permissionDecision "ask" and exits 0: Claude Code shows a permission
# prompt, in auto mode too. Exit 2 would mean deny (hard block), and exit 0 with only
# stderr does nothing -- see code.claude.com/docs/en/hooks, PreToolUse decision control.
# The command is normalised once: backslash-newline joins with a space and the text is
# lowercased, so every pattern is a lowercase ERE. A command word matches anywhere in the
# line, so a mention after a space, slash or separator asks even inside quotes. A quote or
# backslash right before the command word does not (sh -c "git push"). A rule's later
# words must sit in the same command segment: SEG stops at an unquoted ; & | or newline.
# SEG cannot read $( ), backticks, backslashes, unbalanced quotes or the & of a redirection,
# so when the command holds one, a SEG rule also asks on its words anywhere later in the line.
# tests/test_gate_hook.py lists the shapes it misses and the ones it asks on wrongly.

uninspected() {
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"external-action-gate: %s, command not inspected"}}\n' "$1"
  exit 0
}

command -v jq >/dev/null || uninspected "jq missing"
# jq and tr edit the text: bash 3.2's ${x//a/b} takes minutes on a few KB, and a hook that times out does not block.
# The join is a space, not "": echo C:\\<nl>rm stays two words.
COMMAND=$(jq -er '.tool_input.command | split("\\\n") | join(" ")' 2>/dev/null) || uninspected "input not parsed"
[ -z "$COMMAND" ] && exit 0
NL=$'\n'
COMMAND=$(printf '%s' "$COMMAND" | tr '[:upper:]' '[:lower:]') || uninspected "normalise failed"  # bash 3.2 has no ${x,,}

S='[[:space:]]'
Q="'"
SEG="([^;&|${NL}${Q}\"]|${Q}[^${Q}]*${Q}|\"[^\"]*\")*"                   # rest of one command segment, quotes kept whole
B='(^|[;&|(`$[:space:]/])'                                       # command boundary; / catches /usr/bin/git
VALOPT='--(git-dir|work-tree|namespace|config-env)'               # git long opts that take a separate value
GIT="${B}git(${S}+(-c${S}+[^[:space:]]+|-[[:alpha:]]|--[a-z-]+(=[^[:space:]]+)?|${VALOPT}${S}+[^[:space:]]+))*${S}+"
RO="(${S}+(-r${S}*|--repo(${S}+|=))[^[:space:]]+)*${S}+"           # -R/--repo, before or after a gh group
GH="${B}gh${RO}"
END="([;&|)<>\\\`${Q}\"[:space:]]|$)"                                   # a word ends here; deploy.yml is no verb

# label|regex -- every matching label is reported.
RULES=(
  "git push|${GIT}push([^[:alnum:]_-]|$)"
  "git send-pack|${GIT}send-pack([^[:alnum:]_-]|$)"
  "git reset --hard|${GIT}reset${S}(${SEG}${S})?--hard"
  "git checkout/restore .|${GIT}(checkout|restore)(${S}+--)?${S}+\."
  "git clean -f|${GIT}clean${S}(${SEG}${S})?(-[[:alpha:]]*f|--force)"
  "gh pr/issue write|${GH}(pr|issue)${RO}(create|new|merge|close|reopen|comment|review|edit|delete|transfer|ready|lock|update-branch)"
  "gh release write|${GH}release${RO}(create|new|edit|upload)"
  "gh release delete|${GH}release${RO}delete"
  "gh repo write|${GH}repo${RO}(create|new|delete|edit|rename|archive|unarchive|sync|fork)"
  "gh label create|${GH}label${RO}create"
  "gh label/cache/project delete|${GH}(label|cache|project)${RO}delete"
  "gh project edit|${GH}project${RO}edit"
  "gh workflow run|${GH}(workflow${RO}run|run${RO}rerun)"
  "gh workflow/run control|${GH}(workflow${RO}(enable|disable)|run${RO}(cancel|delete))"
  "gh secret write|${GH}(secret|variable)${RO}(set|delete|remove)"
  "gh auth credential|${GH}auth${RO}(token|refresh|login|logout|status(${S}${SEG})?${S}(-[[:alpha:]]*t[[:alpha:]]*|--show-token)(=|${END}))"
  "gh gist write|${GH}gist${RO}(create|new|edit|delete|rename)"
  "gh key/extension/codespace write|${GH}((ssh|gpg)-key${RO}(add|delete)|repo${RO}deploy-key${RO}(add|delete)|ext(ension)?s?${RO}(install|upgrade|remove|uninstall)|(codespace|cs)${RO}delete)"
  "gh api write method|${GH}api${S}${SEG}(-x|--method)(${S}+|=)?(post|put|patch|delete)"
  "gh api with fields (defaults to POST)|${GH}api${S}${SEG}${S}(-f|--field|--raw-field|--input)(${S}|=|$)"
  "publish|${B}((p?npm|yarn)${S}+publish|docker${S}+push|cargo${S}+publish|twine${S}+upload)"
  "worker deploy|worker:deploy|${B}wrangler(@[^[:space:]]+)?${S}(${SEG}${S})?(deploy|publish)${END}"
  "wrangler auth token|${B}wrangler(@[^[:space:]]+)?${S}(${SEG}${S})?auth${S}+token${END}"
  "wrangler write|${B}wrangler(@[^[:space:]]+)?${S}(${SEG}${S})?(secret(${S}+|:)(put|delete|bulk)|delete|rollback|login|versions${S}+upload|d1${S}+(create|time-travel${S}+restore)|kv(${S}+|:)namespace${S}+create|d1${S}+(execute|migrations${S}+apply)${S}${SEG}--remote(=true)?|(kv(${S}+|:)(key|bulk)|r2${S}+object)${S}+(put|delete))${END}"
  "rm -r|${B}rm([[:blank:]]+[^;&|()\`[:space:]]+)*[[:blank:]]+(-[[:alpha:]]*r|--r)"  # --r: GNU takes any prefix of --recursive
)

OPAQUE='\$\(|`|\\|>&|&>'
sq=$(printf '%s' "$COMMAND" | tr -cd "$Q") || uninspected "quote count failed"
dq=$(printf '%s' "$COMMAND" | tr -cd '"') || uninspected "quote count failed"
opaque=0
{ [[ "$COMMAND" =~ $OPAQUE ]] || (( ${#sq} % 2 )) || (( ${#dq} % 2 )); } && opaque=1

matched=()
for rule in "${RULES[@]}"; do
  label=${rule%%|*}
  re=${rule#*|}
  if [[ "$COMMAND" =~ $re ]]; then
    matched+=("$label")
  elif (( opaque )) && [[ $re == *"$SEG"* ]] && [[ "$COMMAND" =~ ${re//"$SEG"/.*} ]]; then
    matched+=("$label (segment not inspectable)")
  fi
done

[ ${#matched[@]} -eq 0 ] && exit 0

labels=$(printf '%s; ' "${matched[@]}")
jq -n --arg r "external-action-gate: ${labels%; } -- needs your explicit go" \
  '{hookSpecificOutput: {hookEventName: "PreToolUse", permissionDecision: "ask", permissionDecisionReason: $r}}'
exit 0
