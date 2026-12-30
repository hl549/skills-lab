#!/usr/bin/env bash
# 一键发布：重建分享页 + 重建镜像 + 强制校验门禁 + 提交推送
# 精选清单: tools/share_select.json
# 用法: bash ~/skills_site/publish.sh ["commit message"]
# N2/R1 加固：校验不过绝不发布；工作区先备份，门禁失败全部恢复，
#         不留半换状态；暂存白名单末端锚定（README.md.private 式伪装不再放行）。
set -euo pipefail
SITE="$HOME/skills_site"
SKILLS="$HOME/.hermes/profiles/trade/skills"
SCRIPTS="$SITE/tools"
cd "$SITE"

# 0. 工作区备份：任何门禁失败都恢复旧产物
BACKUP="$(mktemp -d "$SITE/.publish-backup.XXXXXX")"
trap 'rm -rf "$BACKUP" "${MIRROR_TMP:-}"' EXIT
if [ -d "$SITE/skills" ]; then cp -a "$SITE/skills" "$BACKUP/skills"; fi
if [ -f "$SITE/index.html" ]; then cp -a "$SITE/index.html" "$BACKUP/index.html"; fi
if [ -f "$SITE/skills.json" ]; then cp -a "$SITE/skills.json" "$BACKUP/skills.json"; fi

restore() {
  rm -rf "$SITE/skills" "$SITE/index.html" "$SITE/skills.json"
  { [ -d "$BACKUP/skills" ] && mv "$BACKUP/skills" "$SITE/skills"; } || true
  { [ -f "$BACKUP/index.html" ] && mv "$BACKUP/index.html" "$SITE/index.html"; } || true
  { [ -f "$BACKUP/skills.json" ] && mv "$BACKUP/skills.json" "$SITE/skills.json"; } || true
  rm -rf "$BACKUP"
}

# 1. 重建单文件分享页 + 机器可读索引（只收录 share_select.json 里的精选技能）
python3 "$SCRIPTS/build_share_page.py"
cp "$SCRIPTS/_out/skills_library_share.html" "$SITE/index.html"
cp "$SCRIPTS/_out/skills_library_index.json" "$SITE/skills.json"

# 2. 在临时目录重建精选镜像；符号链接与危险附件直接拒收
MIRROR_TMP="$(mktemp -d "$SITE/.mirror-tmp.XXXXXX")"
python3 - "$SCRIPTS/share_select.json" "$SKILLS" "$MIRROR_TMP/skills" <<'EOF'
import json, shutil, sys
from pathlib import Path
sel = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["selected"]
lib, site = Path(sys.argv[2]), Path(sys.argv[3])
DENY_NAMES = {"credentials", "secrets", "secret", "token", "tokens", "password"}
DENY_PREFIX = (".env", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519")
DENY_EXT = {".pem", ".key", ".p12", ".pfx"}
def denied(p: Path) -> bool:
    name = p.name.lower()
    return (name.startswith(DENY_PREFIX) or name in DENY_NAMES or name == ".ds_store"
            or p.suffix.lower() in DENY_EXT or name.endswith((".bak", "~")))
dirs = {}
for p in sorted(lib.rglob("SKILL.md")):
    rel = p.relative_to(lib)
    if any(part.startswith(".") for part in rel.parts):
        continue
    if p.parent.name in dirs and dirs[p.parent.name] != p.parent:
        sys.exit(f"ABORT: duplicate skill basename: {p.parent.name} ({dirs[p.parent.name]} vs {p.parent})")
    dirs.setdefault(p.parent.name, p.parent)
missing = [n for n in sel if n not in dirs]
if missing:
    sys.exit(f"ABORT: selected skills not found in library: {missing}")
for n in sel:
    src = dirs[n]
    if src.is_symlink() or any(q.is_symlink() for q in src.rglob("*")):
        sys.exit(f"ABORT: symlink inside skill directory: {src}")
    bad = [q for q in src.rglob("*") if q.is_file() and denied(q)]
    if bad:
        sys.exit(f"ABORT: forbidden files in {n}: {[str(b.relative_to(src)) for b in bad]}")
    dst = site / src.relative_to(lib)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(
        "__pycache__", "*.pyc", ".curator_backups", ".git", ".DS_Store"))
print(f"mirror: {len(sel)} curated skills -> {site}")
EOF

# 2b. 公开镜像泛化：个人绝对路径 → ~（只改镜像副本，本地库不动）
python3 - "$MIRROR_TMP/skills" <<'EOF'
import sys
from pathlib import Path
home = str(Path.home())
n_files = n_hits = 0
EXTS = {".md", ".py", ".json", ".txt", ".yaml", ".yml", ".sh", ".mjs", ".js", ".html", ".csv"}
for f in Path(sys.argv[1]).rglob("*"):
    if not f.is_file() or f.suffix not in EXTS:
        continue
    try:
        t = f.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        continue
    if home in t:
        f.write_text(t.replace(home, "~"), encoding="utf-8")
        n_files += 1
        n_hits += t.count(home)
print(f"generalize: {n_hits} personal-path hits -> {n_files} mirrored files")
EOF

# 2c. 换入新镜像（旧产物已在第 0 步备份）
rm -rf "$SITE/skills"
mv "$MIRROR_TMP/skills" "$SITE/skills"
rm -rf "$MIRROR_TMP"

# 3. 强制校验门禁（N2/R1）：失败即恢复工作区，绝不推送
if ! python3 "$SCRIPTS/check_share_page.py"; then
  echo "GATE FAILED — restoring workspace; nothing published." >&2
  restore
  exit 1
fi
rm -rf "$BACKUP"

# 4. 显式暂存 + 意外文件检查（R1：白名单末端锚定，文件条目精确匹配）；commit 失败即停
git add -A
unexpected="$(git diff --cached --name-only | grep -vE '^(index\.html|skills\.json|install\.sh|publish\.sh|README\.md|CONTRIBUTING\.md|config\.yml|llms\.txt|LICENSE|CODEx_REPORT\.md|\.gitignore|skills/.*|tools/.*|\.github/.*)$' || true)"
if [ -n "$unexpected" ]; then
  echo "ABORT: unexpected files staged for commit:" >&2
  printf '%s\n' "$unexpected" >&2
  exit 1
fi
if git diff --cached --quiet; then
  echo "nothing to publish"
else
  git commit -m "${1:-publish: curated site $(date +%Y-%m-%d)}"
  git push origin main
fi
echo "PUBLISHED: https://hl549.github.io/skills-lab/"
