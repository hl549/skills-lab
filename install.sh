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
#
# N3 hardening: every name is validated (slug whitelist, exactly one directory
# containing SKILL.md) BEFORE anything is copied; source/destination overlap and
# symlinks are rejected; copies land on a temp path and are moved into place.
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

# --- pre-validation pass: nothing is touched before every name is verified ---
# Candidate map: directories that actually contain a SKILL.md.
CANDIDATES="$(find "$SRC" -mindepth 2 -maxdepth 3 -name SKILL.md -type f -exec dirname {} \; | sort)"
if [ -d "$DEST" ]; then DEST_ROOT="$(cd "$DEST" && pwd)"; else DEST_ROOT="$DEST"; fi

RESOLVED=()
errors=0
skip=0
for name in "${NAMES[@]}"; do
  # slug whitelist: lowercase letters, digits, single hyphens; no globs/paths
  if ! [[ "$name" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
    echo "[ERROR] '$name' is not a valid skill slug (lowercase letters, digits, hyphens only)" >&2
    errors=$((errors+1)); continue
  fi
  hits="$(printf '%s\n' "$CANDIDATES" | awk -F/ -v n="$name" '$NF==n')"
  count="$(printf '%s\n' "$hits" | grep -c . || true)"
  if [ "$count" -eq 0 ]; then
    echo "[SKIP] $name — not in this repo (see: ./install.sh list)" >&2
    skip=$((skip+1))
  elif [ "$count" -gt 1 ]; then
    echo "[ERROR] '$name': $count matches (need exactly one directory containing SKILL.md)" >&2
    errors=$((errors+1))
  fi
  if [ "$count" -ne 1 ]; then continue; fi
  hit="$hits"
  if [ -L "$hit" ]; then
    echo "[ERROR] $hit is a symlink — refusing" >&2
    errors=$((errors+1)); continue
  fi
  rel="${hit#"$SRC"/}"
  target="$DEST_ROOT/$rel"
  real_hit="$(cd "$(dirname "$hit")" && pwd)/$(basename "$hit")"
  # overlap guard: never let the destination eat the source (or vice versa)
  case "$target" in
    "$real_hit"|"$real_hit"/*)
      echo "[ERROR] destination overlaps source: $target" >&2
      errors=$((errors+1)); continue ;;
  esac
  case "$real_hit" in
    "$DEST_ROOT"/*)
      echo "[ERROR] source is inside destination: $real_hit" >&2
      errors=$((errors+1)); continue ;;
  esac
  RESOLVED+=("$name|$hit|$target|$rel")
done

if [ "${errors:-0}" -gt 0 ]; then
  echo "Aborted: $errors invalid argument(s); nothing was installed." >&2
  exit 1
fi

skip=0
mkdir -p "$DEST"
for entry in ${RESOLVED[@]+"${RESOLVED[@]}"}; do
  IFS='|' read -r name hit target rel <<<"$entry"
  cat_dir="$(dirname "$target")"
  mkdir -p "$cat_dir"
  if [ -L "$cat_dir" ]; then
    echo "[ERROR] category directory is a symlink: $cat_dir" >&2
    exit 1
  fi
  tmp="${target}.tmp-$$"
  rm -rf "$tmp"
  cp -a "$hit" "$tmp"
  if [ -e "$target" ]; then
    echo "[OVERWRITE] $target exists — replacing"
    rm -rf "$target"
  fi
  mv "$tmp" "$target"
  echo "[OK] $name -> $target"
done
echo "Done: ${#RESOLVED[@]} installed, $skip skipped."
echo "Hermes picks up new skills on the next session (or after restart)."