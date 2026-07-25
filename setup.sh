#!/usr/bin/env bash
#
# setup.sh — install the RCC Claude Code skills into your Claude Code skills directory.
#
# Usage:
#   ./setup.sh            # symlink each skill into your Claude config dir (updates on `git pull`)
#   ./setup.sh --copy     # copy skills instead of symlinking (no auto-update)
#   ./setup.sh --help
#
# Environment override:
#   CLAUDE_SKILLS_DIR     where to install skills
#                         (default: $CLAUDE_CONFIG_DIR/skills, else ~/.claude/skills)
#
# NOTE: if CLAUDE_CONFIG_DIR is set, Claude Code reads its personal skills from THERE and
# does not look in ~/.claude at all. Installing to a hardcoded ~/.claude/skills in that
# case puts the skills somewhere nothing loads them -- silently, with no error, and the
# assistant simply behaves as if the skills do not exist.
#
# No data mirror is needed: the RCC docs are fetched live from https://docs.rcc.uchicago.edu
# and https://rcc.uchicago.edu by the rcc-documentation-rag skill.

set -uo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$REPO_DIR/skills"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
SKILLS_DEST="${CLAUDE_SKILLS_DIR:-$CLAUDE_DIR/skills}"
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
if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
  echo
  echo "(CLAUDE_CONFIG_DIR is set, so these went to \$CLAUDE_CONFIG_DIR/skills, not ~/.claude."
  echo " Verify with: claude -p 'List the skills you can invoke with the Skill tool')"
fi
echo
echo "Optional: for the cross-cutting operating rules (auto user detection, tool priority,"
echo "safety), copy the 'Operating rules' block from CLAUDE.md into your \$CLAUDE_CONFIG_DIR"
echo "(or ~/.claude) CLAUDE.md. See README.md."
