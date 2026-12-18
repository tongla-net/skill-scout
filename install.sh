#!/usr/bin/env bash
# skill-scout installer (macOS / Linux)
# Usage: ./install.sh [--force]
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FORCE=false
[ "${1:-}" = "--force" ] && FORCE=true
PAYLOAD=(SKILL.md declined.md proposal-log.jsonl references scripts)
TARGETS=("$HOME/.dsh/skills" "$HOME/.claude/skills" "$HOME/.codex/skills")

install_to() {
  local skills_dir="$1"
  local dest="$skills_dir/skill-scout"
  if [ -d "$dest" ]; then
    if [ "$FORCE" = true ]; then
      rm -rf "$dest"
    else
      echo "[skip] $dest exists (use --force to update)"
      return 1
    fi
  fi
  mkdir -p "$dest"
  for item in "${PAYLOAD[@]}"; do
    [ -e "$SRC/$item" ] && cp -r "$SRC/$item" "$dest/"
  done
  echo "[ok] installed to $dest"
  return 0
}

installed=0
for skills_dir in "${TARGETS[@]}"; do
  agent_home="$(dirname "$skills_dir")"
  [ -d "$agent_home" ] || continue  # agent not present on this machine
  if install_to "$skills_dir"; then installed=$((installed + 1)); fi
done

if [ "$installed" -eq 0 ]; then
  # No known agent found; default to Claude Code's directory and create it.
  if install_to "$HOME/.claude/skills"; then installed=$((installed + 1)); fi
fi

echo "Done ($installed target(s)). Restart your agent session to reload the skill catalog."
