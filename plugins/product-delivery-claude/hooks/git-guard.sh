#!/usr/bin/env bash
# Hard rule: agents commit only on story branches. They do not commit to,
# push to, force-push, or merge into main or master, or merge pull requests.
# The human merges.
#
# Does nothing for other agents or in projects without .agents/.
set -uo pipefail

input="$(cat)"
agent="$(jq -r '.agent_type // ""' <<<"$input")"
case "$agent" in
  product-delivery-claude:*) ;;
  *) exit 0 ;;
esac

cmd="$(jq -r '.tool_input.command // ""' <<<"$input")"
case "$cmd" in *git*|*gh*) ;; *) exit 0 ;; esac

cwd="$(jq -r '.cwd // ""' <<<"$input")"
project="${CLAUDE_PROJECT_DIR:-$cwd}"
[ -d "$project/.agents" ] || [ -d "$cwd/.agents" ] || exit 0

branch="$(git -C "${cwd:-$project}" branch --show-current 2>/dev/null || true)"

block() {
  echo "Delivery rule: $1 Commit on the branch Mira named; Mira opens the pull request once Vera passes, and the human merges." >&2
  exit 2
}

protected='^(main|master)$'
git_sub='(^|[[:space:]])git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+(commit|push|merge|checkout|switch)([[:space:]]|$)'
switch_to_main='(checkout|switch)[[:space:]]+(main|master)([[:space:]]|$)'
force='(--force|[[:space:]]-f([[:space:]]|$)|[[:space:]]\+[^[:space:]])'
to_main='([[:space:]:]|refs/heads/)(main|master)([[:space:]]|$)'
pr_merge='(^|[[:space:]])gh[[:space:]]+pr[[:space:]]+merge'

# Look at each simple command in turn (split on ;, &&, ||, |, and newlines).
while IFS= read -r part; do
  [[ "$part" =~ $pr_merge ]] && block "Only the human merges pull requests."
  [[ "$part" =~ $git_sub ]] || continue
  case "${BASH_REMATCH[3]}" in
    checkout|switch)
      [[ "$part" =~ $switch_to_main ]] && branch="main" ;;
    commit)
      [[ "$branch" =~ $protected ]] && block "Don't commit on $branch." ;;
    merge)
      [[ "$branch" =~ $protected ]] && block "Don't merge into $branch." ;;
    push)
      [[ "$part" =~ $force ]] && block "Never force-push."
      [[ "$part" =~ $to_main ]] && block "Don't push to main."
      [[ "$branch" =~ $protected ]] && block "Don't push from $branch." ;;
  esac
done < <(awk '{ gsub(/&&|[|][|]|;|[|]/, "\n"); print }' <<<"$cmd")
exit 0
