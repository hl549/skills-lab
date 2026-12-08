#!/usr/bin/env bash
# Install curated skills from this repo into a Hermes skills directory.
#
# Usage:
#   ./install.sh list                          list installable skills
#   ./install.sh --dest DIR name1 [name2 ...]  install into DIR (keeps category/name layout)
#   ./install.sh name1 [name2 ...]             uses $HERMES_SKILLS_DIR, else ~/.hermes/skills if present
#
# Examples:
#   ./install.sh --dest ~/.hermes/skills literature-review-pipeline xlsx-workflows
#   HERMES_SKILLS_DIR=~/.hermes/profiles/trade/skills ./install.sh artifact-review
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$HERE/skills"

list_skills() {
  find "$SRC" -name SKILL.md -type f | sort | while read -r f; do
    d="$(dirname "$f")"
    rel="${d#"$SRC"/}"
    name="$(basename "$d")"
    desc="$(sed -n 's/^description:[[:space:]]*//p' "$f" | head -1 | cut -c1-72)"
    printf '  %-34s %s\n' "$name" "$desc"
    printf '  %-34s (%s)\n' "" "$rel"
  done
}

if [ ! -d "$SRC" ]; then
  echo "ERROR: $SRC not found — run from a git clone of the repo root." >&2
  exit 1
fi

DEST=""
NAMES=()
while [ $# -gt 0 ]; do
  case "$1" in
    list) list_skills; exit 0 ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    --dest|-d) DEST="${2:?--dest needs a directory}"; shift 2 ;;
    *) NAMES+=("$1"); shift ;;
  esac
done

if [ "${#NAMES[@]}" -eq 0 ]; then
  echo "Usage: ./install.sh [--dest DIR] <skill-name>..."
  echo "       ./install.sh list"
  echo "Each skill directory is copied as-is into DIR, preserving the category/name layout."
  exit 1
fi

if [ -z "$DEST" ]; then
  if [ -n "${HERMES_SKILLS_DIR:-}" ]; then
    DEST="$HERMES_SKILLS_DIR"
  elif [ -d "$HOME/.hermes/skills" ]; then
    DEST="$HOME/.hermes/skills"
  else
    echo "ERROR: no destination. Use --dest DIR or set HERMES_SKILLS_DIR." >&2
    echo "  Hermes layouts: ~/.hermes/skills (default profile)" >&2
    echo "                  ~/.hermes/profiles/<profile>/skills" >&2
    exit 1
  fi
fi

mkdir -p "$DEST"
ok=0; skip=0
for name in "${NAMES[@]}"; do
  hit="$(find "$SRC" -type d -name "$name" -print -quit)"
  if [ -z "$hit" ]; then
    echo "[SKIP] $name — not in this repo (see: ./install.sh list)" >&2
    skip=$((skip+1)); continue
  fi
  rel="${hit#"$SRC"/}"
  mkdir -p "$DEST/$(dirname "$rel")"
  if [ -e "$DEST/$rel" ]; then
    echo "[OVERWRITE] $DEST/$rel exists — replacing"
    rm -rf "$DEST/$rel"
  fi
  cp -a "$hit" "$DEST/$rel"
  echo "[OK] $name -> $DEST/$rel"
  ok=$((ok+1))
done
echo "Done: $ok installed, $skip skipped."
echo "Hermes picks up new skills on the next session (or after restart)."