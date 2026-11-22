#!/usr/bin/env bash
# Copies the squad plugin's shared "Squad reference" section into every squad agent.
#
# Source of truth: plugins/squad/shared/squad-reference.md
# Targets:         plugins/squad/agents/*.agent.md, between the squad-shared:start and squad-shared:end markers
#
# Usage:
#   scripts/sync-squad-shared.sh           # rewrite the section in every agent
#   scripts/sync-squad-shared.sh --check   # exit 1 if any agent is out of date (used in CI)
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
src="$root/plugins/squad/shared/squad-reference.md"

if [[ ! -f "$src" ]]; then
  echo "Missing $src" >&2
  exit 1
fi

render() {
  SHARED="$src" perl -0pe '
    BEGIN { local $/; open my $f, "<", $ENV{SHARED} or die "cannot read $ENV{SHARED}"; $s = <$f>; $s =~ s/\s+\z// }
    s/<!-- squad-shared:start.*?<!-- squad-shared:end -->/$s/s
  ' "$1"
}

status=0
for f in "$root"/plugins/squad/agents/*.agent.md; do
  if ! grep -q 'squad-shared:start' "$f" || ! grep -q 'squad-shared:end' "$f"; then
    echo "Missing squad-shared markers: $f" >&2
    status=1
    continue
  fi
  if [[ "${1:-}" == "--check" ]]; then
    if ! diff -q <(render "$f") "$f" >/dev/null; then
      echo "Out of date: $f (run scripts/sync-squad-shared.sh)" >&2
      status=1
    fi
  else
    render "$f" > "$f.tmp" && mv "$f.tmp" "$f"
    echo "Synced $f"
  fi
done

if [[ "${1:-}" == "--check" && $status -eq 0 ]]; then
  echo "Squad agents share the current reference section."
fi
exit $status
