#!/usr/bin/env bash
# Hard rule: no new UI component without the human's approval.
#
# Blocks a Product Delivery agent's Write that would create a new file under the component paths
# listed in .agents/frontend.md or .agents/mobile.md ("Component paths: a/**, b/**"),
# unless that file's path appears in the same file's "## Approved components" section.
# Does nothing for other agents, for existing files, or in projects without .agents/.
set -uo pipefail

input="$(cat)"
agent="$(jq -r '.agent_type // ""' <<<"$input")"
case "$agent" in
  product-delivery-claude:*) ;;
  *) exit 0 ;;
esac

file="$(jq -r '.tool_input.file_path // ""' <<<"$input")"
[ -n "$file" ] || exit 0
[ -e "$file" ] && exit 0   # editing an existing file isn't creating a component

project="${CLAUDE_PROJECT_DIR:-$(jq -r '.cwd // ""' <<<"$input")}"
[ -d "$project/.agents" ] || exit 0
rel="${file#"$project"/}"

for spec in "$project/.agents/frontend.md" "$project/.agents/mobile.md"; do
  [ -f "$spec" ] || continue
  line="$(grep -m1 -i '^Component paths:' "$spec" || true)"
  [ -n "$line" ] || continue
  globs="${line#*:}"
  globs="${globs%%(*}"
  IFS=', ' read -r -a list <<<"$globs"
  for glob in "${list[@]}"; do
    [ -n "$glob" ] || continue
    pattern="${glob//\*\*/*}"
    # shellcheck disable=SC2053  # unquoted on purpose: glob match
    if [[ "$rel" == $pattern ]]; then
      approved="$(awk '/^## Approved components/{f=1; next} /^## /{f=0} f' "$spec")"
      if grep -qF -- "$rel" <<<"$approved"; then
        exit 0
      fi
      echo "Delivery rule: $rel would be a new UI component, and it isn't listed under Approved components in ${spec#"$project"/}. Only the human can approve a new component, in any mode. Send Mira the request marked NEEDS HUMAN DECISION: new component, and add the row only after the human says yes." >&2
      exit 2
    fi
  done
done
exit 0
