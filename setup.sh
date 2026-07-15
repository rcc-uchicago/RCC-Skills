#!/usr/bin/env bash
#
# setup.sh — install the RCC Claude Code skills into your Claude Code skills directory.
#
# Usage:
#   ./setup.sh            # symlink each skill into ~/.claude/skills (updates on `git pull`)
#   ./setup.sh --copy     # copy skills instead of symlinking (no auto-update)
#   ./setup.sh --help
#
# Environment override:
#   CLAUDE_SKILLS_DIR     where to install skills (default: ~/.claude/skills)
#
# No data mirror is needed: the RCC docs are fetched live from https://docs.rcc.uchicago.edu
# and https://rcc.uchicago.edu by the rcc-documentation-rag skill.

set -uo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$REPO_DIR/skills"
SKILLS_DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
MODE="symlink"

for arg in "$@"; do
  case "$arg" in
    --copy)    MODE="copy" ;;
    -h|--help) sed -n '2,14p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Unknown option: $arg (use --help)" >&2; exit 2 ;;
  esac
done

printf '\n=== Installing RCC skills → %s  (mode: %s) ===\n' "$SKILLS_DEST" "$MODE"
mkdir -p "$SKILLS_DEST"

count=0
for d in "$SKILLS_SRC"/*/; do
  [ -f "${d}SKILL.md" ] || continue
  name="$(basename "$d")"
  target="$SKILLS_DEST/$name"
  if [ "$MODE" = "symlink" ]; then
    ln -sfn "${d%/}" "$target"
    echo "  linked  $name"
  else
    rm -rf "$target"
    cp -a "${d%/}" "$target"
    echo "  copied  $name"
  fi
  count=$((count + 1))
done

if [ "$count" -eq 0 ]; then
  echo "No skills found under $SKILLS_SRC — is this the repo root?" >&2
  exit 1
fi

printf '\n=== Done: installed %d skill(s) ===\n' "$count"
echo "Start Claude Code and ask an RCC question — the right skill loads automatically."
echo
echo "Optional: for the cross-cutting operating rules (auto user detection, tool priority,"
echo "safety), copy the 'Operating rules' block from CLAUDE.md into your ~/.claude/CLAUDE.md."
echo "See README.md."
