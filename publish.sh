#!/usr/bin/env bash
# 一键发布：重建分享页 + 同步「精选」技能镜像 + 提交推送
# 精选清单: ~/.hermes/profiles/trade/skills/productivity/skills-library-curation/scripts/share_select.json
# 用法: bash ~/skills_site/publish.sh
set -euo pipefail
SITE="$HOME/skills_site"
SKILLS="$HOME/.hermes/profiles/trade/skills"
SCRIPTS="$SKILLS/productivity/skills-library-curation/scripts"

# 1. 重建单文件分享页 + 机器可读索引（只收录 share_select.json 里的精选技能）
python3 "$SCRIPTS/build_share_page.py"
cp "$HOME/skills_audit/skills_library_share.html" "$SITE/index.html"
cp "$HOME/skills_audit/skills_library_index.json" "$SITE/skills.json"

# 2. 重建精选镜像（只复制入选技能目录，保留 category/name 结构）
rm -rf "$SITE/skills"
python3 - "$SCRIPTS/share_select.json" "$SKILLS" "$SITE/skills" <<'EOF'
import json, shutil, sys
from pathlib import Path
sel = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["selected"]
lib, site = Path(sys.argv[2]), Path(sys.argv[3])
dirs = {}
for p in lib.rglob("SKILL.md"):
    rel = p.relative_to(lib)
    if any(part.startswith(".") for part in rel.parts):
        continue
    dirs.setdefault(p.parent.name, p.parent)
missing = [n for n in sel if n not in dirs]
if missing:
    sys.exit(f"ABORT: selected skills not found in library: {missing}")
for n in sel:
    src = dirs[n]
    dst = site / src.relative_to(lib)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(
        "__pycache__", "*.pyc", ".curator_backups", ".git", ".DS_Store"))
print(f"mirror: {len(sel)} curated skills -> {site}")
EOF

# 2b. 公开镜像泛化：个人绝对路径 → ~（只改镜像副本，本地库不动）
python3 - "$SITE/skills" <<'EOF'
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

# 3. 提交并推送（GitHub Pages 1–2 分钟内自动更新）
cd "$SITE"
git add -A
git commit -m "publish: curated site $(date +%Y-%m-%d)" || echo "nothing to commit"
git push origin main
echo "PUBLISHED: https://hl549.github.io/skills-lab/"
