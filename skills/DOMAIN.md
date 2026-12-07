# Domain layer — 研究流程分类视图

生成: 2026-12-06。目录结构（category/name）保持不变；本文件是**管理视图**，
用于分组审计、benchmark 和新技能归类。路由仍以各 SKILL.md 的 description 为准。

## 分类规则

1. 每个技能有且只有一个**主域**（下表）；未列出的一律归 `generic`（通用工具）。
2. 域按**研究工作流阶段**划分，不按工具类型；工具类型仍是目录 category（与上游对齐）。
3. 新建技能时必须在创建说明里指定主域；改域 = 改本表一行，不动目录。
4. 域视图用于：按域审计覆盖缺口、按域跑 routing benchmark（见
   productivity/skills-library-curation/scripts/skill_bench.py）。
5. 固定域列表（不许临时发明）：

| 域 | 含义 |
|---|---|
| lit | 文献检索、筛选、精读、知识沉淀 |
| sim | 模拟、数值计算与验证 |
| fig | 数据处理、图表与交付物检查 |
| write | 论文/报告/幻灯片写作与文档产出 |
| procure | 实验设备与耗材采购、价格 |
| deliver | 成品交付、归档 |
| platform | Hermes 平台与 agent 元能力 |
| games | 侧项目（棋盘游戏 / AI agent 对弈） |
| generic | 其余通用工具（github、mlops、apple、media…） |

## 映射

- **lit**: literature-review-pipeline, arxiv, openalex-bulk-retrieval,
  paper-close-reading, lit-fulltext-enrich-audit, grounded-citations,
  web-retrieval, llm-wiki, blogwatcher
- **sim**: bubble-plume-sim, monte-carlo-verification, numerical-engine-inplace-opt
- **fig**: scientific-figures, xlsx-workflows, artifact-review, ocr-and-documents
- **write**: research-paper-writing, cjk-pdf-reports, presentation-workflows,
  pdf, nano-pdf, humanizer, docx
- **procure**: lab-equipment-procurement, retail-price-lookup,
  product-price-monitor, catalog-product-page-links
- **deliver**: wechat-delivery, delivery-bundle, chat-history-archiving
- **platform**: hermes-agent, hermes-messaging-gateway, hermes-model-routing,
  computer-use, external-coding-agents, external-agent-job-supervision,
  merge-reconciler, repo-selfserve-english, skills-library-curation,
  session-librarian
- **games**: board-game-analysis, scotland-yard-sim
- **generic**: 其余全部（含 github/*、mlops/*、apple/*、smart-home/*、email/*、
  finance/*、media/*、creative/* 除 scientific-figures、productivity/* 除上列、
  social-media/xurl、note-taking/obsidian、devops/*、image-processing）

## 维护

- 域覆盖缺口检查：某域连续 N 周无命中 → 在审计里标记。
- benchmark 回归：库结构或 description 变更后，重跑 skill_bench，
  各域命中率不得低于上次（见 benchmark 报告）。