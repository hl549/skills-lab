#!/usr/bin/env bash
# 一键发布：重建分享页 + 同步技能镜像 + 提交推送
# 用法: bash ~/skills_site/publish.sh
set -euo pipefail
SITE="$HOME/skills_site"
SKILLS="$HOME/.hermes/profiles/trade/skills"

python3 "$SKILLS/productivity/skills-library-curation/scripts/build_share_page.py"
cp "$HOME/skills_audit/skills_library_share.html" "$SITE/index.html"

rsync -a --delete \
  --exclude '.curator_backups' --exclude '__pycache__' --exclude '*.pyc' \
  --exclude '.git' --exclude '.DS_Store' \
  "$SKILLS/" "$SITE/skills/"

cd "$SITE"
git add -A
git commit -m "site sync $(date +%Y-%m-%d)" || echo "nothing to commit"
git push origin main
echo "PUBLISHED: https://hl549.github.io/skills-lab/"