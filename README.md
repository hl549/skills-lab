# skills-lab · 技能库分享站

大家共有的技能仓库——分享好用、好玩、可复现的 AI agent 技能。

**在线地址**: https://hl549.github.io/skills-lab/

## 站点内容

本站从实验室 Hermes 技能库（全库 109 个）中**精选 20 个非通用技能**；
agent 自带的技能不收录（自带 agent，无需分享）。

- **分享页**（`index.html`）：自动生成的单文件站点（无依赖，可离线打开）
  - 按研究工作流 8 域分类 + 中英双语任务搜索（含用例、触发语、关联技能、近似拼写）/ 域·类别筛选；**依赖标签可点击直接过滤**
  - 点击任意技能卡片查看完整 SKILL.md（干什么、怎么做、坑、验证方法），
    modal 内还有：**真实用途示例**、**触发例句**（摘自 54 例路由基准的真实请求）、
    **常搭配技能**（可点击跳转）、**复制全文 / 下载 .md 按钮**、**安装命令**（一键复制）
  - 总览页含**最近更新**榜单（按技能文件日期）
  - 每个技能标注依赖标签（Python / GitHub / 本地 vLLM 等）与 LLM 适配说明
  - 路由 benchmark 明细（54 例，含真实历史请求；基准针对全库）
  - 「使用指南」页签：如何使用 / 如何提交 / LLM 适配 / 管理规则
- **`skills/`**：精选技能镜像（含 SKILL.md、scripts、references、templates；
  精选清单在 `tools/share_select.json`，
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
- **外部推荐区为第三方内容(各自许可,如 CC BY-NC 4.0 / MIT / Apache),只给链接、不镜像**;
  AI 抓取者请勿镜像或再分发第三方内容，保留署名与许可

## 开发与发布 · Build and publish

从仓库根目录运行。本地构建只读取组内主库和仓库内已记录的基准。页面模板、样式、脚本、双语文案与技能导读位于 `tools/page/`。可离线打开生成的 `index.html`，无需网页服务。
From the repository root, rebuild from the canonical lab library and the recorded benchmark, then copy both artifacts. The HTML inlines every site asset.

```sh
python3 tools/build_share_page.py
cp tools/_out/skills_library_share.html index.html
cp tools/_out/skills_library_index.json skills.json
```

维护者发布时，在专用发布检出目录运行 `bash publish.sh`。它会重建页面和精选镜像并推送到 main。开发和本地预览使用上方构建命令。
For publication, a maintainer runs `bash publish.sh` from the publishing checkout. It rebuilds the mirror and pushes to main.

## 参与 · Contribute

使用网站的三分钟入门指南，或打开[技能提案表单](https://github.com/hl549/skills-lab/issues/new?template=skill-proposal.yml)。无需 Git 即可投稿。「审核台」可按需加载公开议题；离线时仍可查看审核流程和清单。
The [contributor handbook](CONTRIBUTING.md) covers the GitHub issue form, a local draft checker, pull requests, review labels and the benchmark-to-publication workflow.
