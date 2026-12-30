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
# R2: clean up a half-copied temp dir on any exit path
CURRENT_TMP=""
OLD_KEEP=""
cleanup_tmp() {
  if [ -n "$CURRENT_TMP" ]; then rm -rf "$CURRENT_TMP"; fi
  if [ -n "$OLD_KEEP" ]; then rm -rf "$OLD_KEEP"; fi
}
trap cleanup_tmp EXIT
trap 'cleanup_tmp; exit 1' INT TERM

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
# R2: resolve the destination physically (realpath -m also walks symlinked
# parents of not-yet-existing paths) so a symlinked --dest cannot sneak past
# the overlap guard below.
if command -v realpath >/dev/null 2>&1; then
  DEST_ROOT="$(realpath -m "$DEST")" || DEST_ROOT="$DEST"
elif [ -d "$DEST" ]; then
  DEST_ROOT="$(cd "$DEST" && pwd -P)"
else
  DEST_ROOT="$DEST"
fi

R_NAMES=(); R_HITS=(); R_TARGETS=(); R_RELS=()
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
  # R2: a skill dir that is — or contains — a symlink could redirect the copy
  if [ -L "$hit" ] || [ -n "$(find "$hit" -type l -print -quit 2>/dev/null)" ]; then
    echo "[ERROR] $hit is (or contains) a symlink — refusing" >&2
    errors=$((errors+1)); continue
  fi
  rel="${hit#"$SRC"/}"
  target="$DEST_ROOT/$rel"
  real_hit="$(cd "$(dirname "$hit")" && pwd -P)/$(basename "$hit")"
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
  R_NAMES+=("$name"); R_HITS+=("$hit"); R_TARGETS+=("$target"); R_RELS+=("$rel")
done

if [ "${errors:-0}" -gt 0 ]; then
  echo "Aborted: $errors invalid argument(s); nothing was installed." >&2
  exit 1
fi

mkdir -p "$DEST"
if [ "${#R_NAMES[@]}" -gt 0 ]; then
for idx in "${!R_NAMES[@]}"; do
  name="${R_NAMES[$idx]}"; hit="${R_HITS[$idx]}"; target="${R_TARGETS[$idx]}"; rel="${R_RELS[$idx]}"
  if [ -L "$target" ]; then
    echo "[ERROR] destination is a symlink: $target" >&2
    exit 1
  fi
  cat_dir="$(dirname "$target")"
  mkdir -p "$cat_dir"
  if [ -L "$cat_dir" ]; then
    echo "[ERROR] category directory is a symlink: $cat_dir" >&2
    exit 1
  fi
  CURRENT_TMP="${target}.tmp-$$"
  rm -rf "$CURRENT_TMP"
  cp -a "$hit" "$CURRENT_TMP"
  if [ -e "$target" ]; then
    # R2: move the old install aside first — a failed swap can restore it
    echo "[OVERWRITE] $target exists — replacing"
    OLD_KEEP="${target}.old-$$"
    rm -rf "$OLD_KEEP"
    mv "$target" "$OLD_KEEP"
    if ! mv "$CURRENT_TMP" "$target"; then
      mv "$OLD_KEEP" "$target"
      OLD_KEEP=""
      echo "[ERROR] swap failed for $name — previous copy restored" >&2
      exit 1
    fi
    rm -rf "$OLD_KEEP"
    OLD_KEEP=""
  else
    mv "$CURRENT_TMP" "$target"
  fi
  CURRENT_TMP=""
  echo "[OK] $name -> $target"
done
fi
echo "Done: ${#R_NAMES[@]} installed, $skip skipped."
echo "Hermes picks up new skills on the next session (or after restart)."