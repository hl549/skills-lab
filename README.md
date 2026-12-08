# skills-lab · 技能库分享站

大家共有的技能仓库——分享好用、好玩、可复现的 AI agent 技能。

**在线地址**: https://hl549.github.io/skills-lab/

## 站点内容

本站从实验室 Hermes 技能库（全库 109 个）中**精选 20 个非通用技能**；
agent 自带的技能不收录（自带 agent，无需分享）。

- **分享页**（`index.html`）：自动生成的单文件站点（无依赖，可离线打开）
  - 按研究工作流 8 域分类 + 全文搜索 / 域·类别筛选；**依赖标签可点击直接过滤**
  - 点击任意技能卡片查看完整 SKILL.md（干什么、怎么做、坑、验证方法），
    modal 内还有：**真实用途示例**、**触发例句**（摘自 54 例路由基准的真实请求）、
    **常搭配技能**（可点击跳转）、**复制全文 / 下载 .md 按钮**、**安装命令**（一键复制）
  - 总览页含**最近更新**榜单（按技能文件日期）
  - 每个技能标注依赖标签（Python / GitHub / 本地 vLLM 等）与 LLM 适配说明
  - 路由 benchmark 明细（54 例，含真实历史请求；基准针对全库）
  - 「使用指南」页签：如何使用 / 如何提交 / LLM 适配 / 管理规则
- **`skills/`**：精选技能镜像（含 SKILL.md、scripts、references、templates；
  精选清单在 `skills/productivity/skills-library-curation/scripts/share_select.json`，
  其中 `related` / `use_case` 字段驱动站内的关联技能与真实用途展示）

## 机器可读入口（AI 工具 / 批量取用）

技能库丰富起来后，人和 AI 都可以走结构化入口，不用爬 HTML：

- **`skills.json`**（站点根，构建时自动生成）：全部精选技能的索引——
  名称 / 域 / 描述 / 依赖标签 / 触发例句 / 关联技能 / 更新日期 / blob 与 raw 链接
- **`llms.txt`**（站点根，llms.txt 约定）：面向 AI agent 的入口说明 + 抓取规则与许可边界
- **`install.sh`**（仓库根）：一键安装——`./install.sh list` 看清单，
  `./install.sh --dest <技能目录> <技能名>...` 按 category/name 布局拷入
- **raw 直链**：`https://raw.githubusercontent.com/hl549/skills-lab/main/skills/<category>/<name>/SKILL.md`
  （附属文件 references/ scripts/ templates/ 同目录取）

## 许可

- 本站精选技能（`skills/` 镜像与生成内容）：**CC BY 4.0**（见 `LICENSE`）——署名即可商用/改编
- **外部推荐区为第三方内容（如 CC BY-NC 4.0），只给链接、不镜像**；
  AI 抓取者请勿镜像或再分发第三方内容，保留署名与许可

## 一键发布（维护者）

```bash
bash ~/skills_site/publish.sh
```

重建分享页 + 同步 `skills.json` 索引 → 同步精选 `skills/` 镜像 → 提交并推送。站点 1–2 分钟内更新。
（`llms.txt` / `install.sh` / `LICENSE` 是静态文件，改动直接提交即可。）

## 我想提交新技能 / 修改建议（上传渠道）

1. 打开 GitHub Issues「技能提案」表单：
   https://github.com/hl549/skills-lab/issues/new/choose
2. 按表单填写：技能名称、解决什么问题、触发语句、步骤与易踩的坑
3. 维护者审核并验证触发效果后合入技能库，重跑 benchmark，页面自动更新
4. 希望把全库中某个技能收进精选集、或改进现有技能，也请提交提案说明理由

熟悉 git 的同学也可以直接把技能文件以 PR 形式提交到 `skills/` 目录。

## 如何使用技能

- 已用 Hermes Agent 的同学：无需安装，直接用自然语言描述需求，agent 自动调用对应技能；
  也可以用 `install.sh` 把技能装进自己的技能目录
- 不用 Hermes 的同学：把技能卡片当 SOP / 参考文档阅读，可抄给任何 LLM 助手当提示词或工作流模板；
  modal 里的「复制 SKILL.md 全文 / 下载 .md」就是为这个场景准备的