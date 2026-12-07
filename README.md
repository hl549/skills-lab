# skills-lab · 技能库分享站

大家共有的技能仓库——分享好用、好玩、可复现的 AI agent 技能。

**在线地址**: https://hl549.github.io/skills-lab/

## 站点内容

本站从实验室 Hermes 技能库（全库 103 个）中**精选 20 个非通用技能**；
agent 自带的技能不收录（自带 agent，无需分享）。

- **分享页**（`index.html`）：自动生成的单文件站点（无依赖，可离线打开）
  - 按研究工作流 8 域分类 + 全文搜索 / 域·类别筛选
  - 点击任意技能卡片查看完整 SKILL.md（干什么、怎么做、坑、验证方法）
  - 每个技能标注依赖标签（Python / GitHub / 本地 vLLM 等）与 LLM 适配说明
  - 路由 benchmark 明细（54 例，含真实历史请求；基准针对全库）
  - 「使用指南」页签：如何使用 / 如何提交 / LLM 适配 / 管理规则
- **`skills/`**：精选技能镜像（含 SKILL.md、scripts、references、templates；
  精选清单在 `skills/productivity/skills-library-curation/scripts/share_select.json`）

## 一键发布（维护者）

```bash
bash ~/skills_site/publish.sh
```

重建分享页 → 同步精选 `skills/` 镜像 → 提交并推送。站点 1–2 分钟内更新。

## 我想提交新技能 / 修改建议（上传渠道）

1. 打开 GitHub Issues「技能提案」表单：
   https://github.com/hl549/skills-lab/issues/new/choose
2. 按表单填写：技能名称、解决什么问题、触发语句、步骤与易踩的坑
3. 维护者审核并验证触发效果后合入技能库，重跑 benchmark，页面自动更新
4. 希望把全库中某个技能收进精选集、或改进现有技能，也请提交提案说明理由

熟悉 git 的同学也可以直接把技能文件以 PR 形式提交到 `skills/` 目录。

## 如何使用技能

- 已用 Hermes Agent 的同学：无需安装，直接用自然语言描述需求，agent 自动调用对应技能
- 不用 Hermes 的同学：把技能卡片当 SOP / 参考文档阅读，可抄给任何 LLM 助手当提示词或工作流模板
