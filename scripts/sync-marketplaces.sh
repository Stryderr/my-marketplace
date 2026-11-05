#!/usr/bin/env bash
# Keeps the Copilot marketplace file in sync with the Claude one.
#
# Source of truth:  .claude-plugin/marketplace.json   (Claude Code reads this)
# Generated mirror: .github/plugin/marketplace.json   (GitHub Copilot reads this)
#
# Usage:
#   scripts/sync-marketplaces.sh           # regenerate the mirror
#   scripts/sync-marketplaces.sh --check   # exit 1 if the mirror is out of date (used in CI)
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
src="$root/.claude-plugin/marketplace.json"
dst="$root/.github/plugin/marketplace.json"

if [[ ! -f "$src" ]]; then
  echo "Missing $src" >&2
  exit 1
fi

if [[ "${1:-}" == "--check" ]]; then
  if [[ ! -f "$dst" ]] || ! diff -u "$src" "$dst" >/dev/null; then
    echo "Out of sync: run scripts/sync-marketplaces.sh and commit the result." >&2
    [[ -f "$dst" ]] && diff -u "$src" "$dst" >&2 || true
    exit 1
  fi
  echo "Marketplace files are in sync."
  exit 0
fi

mkdir -p "$(dirname "$dst")"
cp "$src" "$dst"
echo "Synced $dst"
