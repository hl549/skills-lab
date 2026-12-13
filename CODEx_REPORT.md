# Skills Lab redesign report

The redesigned site is in `index.html` on the `codex-redesign-62` working tree, based on `3a03d41`. It contains 20 curated skills in eight research domains, two attributed external recommendations, and the original 54 routing cases. Open it directly from disk. The site needs no build server, account, fonts download or API response to browse, search or read skills.

**Commit status.** The managed filesystem mounted this checkout’s `.git` directory read-only. Git could not create `.git/index.lock`. The approval service rejected the request to stage files with “approval request failed.” The branch therefore still points to `3a03d41`; the changes are in the working tree. A two-part Git mail patch is available at `tools/_out/skills-lab-redesign.mbox` for a writable checkout of the base commit. The first patch contains the contribution workflow and the second contains the site, build sources, fixed inputs and this report. The patch excludes the run logs and brief. In a clean writable checkout at the base commit, Git can import the series with `git am /path/to/skills-lab-redesign.mbox`. There was no push or deployment.

## What changed

| Area | Implementation and rationale |
| --- | --- |
| Search | Results rank names, task titles, descriptions, both languages’ domain and tool labels, categories, recorded triggers, practice prompts, use cases and related names. Words may match across fields. Exact matches outrank approximate matches. English words support single edits and adjacent swaps. Longer Chinese phrases also support approximate substring matching. Results highlight the actual source text and expose the matching field when it would otherwise be hidden. Search has a 120 ms debounce, live count, removable dependency filter, keyboard access, clear action and empty-state suggestions. |
| Introduction | The overview offers a real entry point into paper reading, a three-minute guide, library totals, eight clickable domain tiles and the five most recent updates. The guide explains a skill as a reusable Hermes SOP, includes install and invocation commands, then offers an expandable site tour, FAQ, glossary, contribution instructions and maintainer rules. |
| Usage | Every curated skill has a bilingual task title, practice prompt, sequence of actions and specific pitfall. The dialog separates authored practice prompts from verbatim benchmark queries. Two skills have no recorded trigger, so their practice prompts are identified as examples. All detected tool tags are available as filters. Readers can install a complete folder, fetch only the Markdown, copy it into another assistant, or read it as a checklist. The rendered body, complete Markdown copy/download, metadata, use case, related skills and GitHub/raw links are preserved. |
| Submission | The bilingual GitHub Issue Form collects the domain, problem, triggers, steps, verification, pitfalls, dependencies, rights/credit and public contact. The Python checker validates a draft locally and prints editable Markdown. A second issue template accepts that output in one paste. CONTRIBUTING.md covers the browser route and a source-draft PR route that survives mirror regeneration. |
| Review | The review desk explains five lifecycle statuses and six checks offline. Loading the live queue is an explicit action. It requests public open issues labeled `skill-submission`, omits credentials, requests no HTTP caching and retains only the number, title and known stage in page memory. It handles pagination, duplicate rows, pull requests, empty results, request failures, rate limits and a nine-second timeout. The only browser storage write is the existing language preference. |

The template, CSS, browser logic and bilingual text now live under `tools/page/`. The Python builder inlines them and embeds the curated Markdown in the generated HTML. It counts library directories and opens only selected first-party documents. The index preserves the original top-level and per-skill keys. The overview and footer distinguish curated CC BY 4.0 material from the link-only CC BY-NC 4.0 recommendations. Their descriptions come from the supplied recommendation metadata.

The publication script now uses the repository's builder, selection and output directory. This prevents a later publication from restoring the previous design. A normal build only reads the canonical library. The canonical `skills-library-curation` document has a newer modification date and word count than the starting mirror; the regenerated index reflects that source.

## Manual acceptance checks

1. **Discovery and search.** Open `index.html`. Select a domain tile, then narrow by category. Press `/` from the guide to focus search. Start with cleared filters and try `literatuer`, `pyhton`, `原有主题色`, `原有主提色`, `1300+` and `fulltext`. Check the highlights in names, tools, recorded prompts, use cases and related names. Search for an unrelated string, follow a suggestion and try reset. Esc clears the text and preserves the selected filters.
2. **Onboarding and language.** Follow the overview's example card and quickstart. Inspect the three steps, sample prompt, copy buttons, site tour, FAQ and glossary. Toggle 中文/EN, reload and check the remembered choice. Open `index.html#guide` directly. Browse all six views offline.
3. **Using a skill.** Open the paper-reading skill. Compare its practice prompt to its original benchmark request. Inspect the tools, use case, workflow and pitfall. Follow a related skill, then click a tool tag to return to filtered results. In the dialog, copy both install commands, expand the full document, and compare copied and downloaded Markdown. Try `lit-fulltext-enrich-audit` to see a skill with a practice prompt and no recorded example. Use Tab, Shift+Tab and Esc to check native dialog focus on your browser.
4. **Submitting.** Follow the example draft and command in CONTRIBUTING.md. The checker prints a proposal body. Try the checked-draft template and the beginner form without sending either. Remove the verification heading or give the draft an uppercase name; check for a nonzero exit, an error on stderr and no issue body on stdout.
5. **Reviewing.** Open Review desk offline and read the lifecycle and checklist. Select Load proposals offline to see the retry message. With a connection, request the list and compare it with the linked GitHub search. Labeled issues should show their stage. A repository with no matching issues should show the empty state. The button for another page appears when there may be more results.
6. **Existing workflows.** Count the five recent entries, open both external project cards and inspect attribution and license. Open Benchmark and inspect the requests, expected/selected skills, notes and pass status. Check `skills.json`, `llms.txt`, and the raw and blob links. At a narrow width, check horizontal navigation, the benchmark table, dialog scrolling and visible keyboard focus. Check light and dark system themes.

## Checks run

- Compiled the builder after edit rounds with `python3 -m py_compile tools/build_share_page.py`. Compiled the checker and shared parser as well.
- Ran the builder, copied both outputs to the root, independently parsed the generated JSON, and compared both root artifacts byte-for-byte with the builder outputs. A repeat build with the same inputs on the same day produced identical artifacts.
- Ran `python3 tools/check_share_page.py`. The embedded payload parsed, all **254** i18n keys had both translations and matching placeholders, the fixed selection, recommendations and benchmark matched, and both artifacts passed home-path and credential-pattern scans. This reusable check also syntax-checks the extracted JS when Node is available.
- Compared the published metadata and original 54 requests with commit `3a03d41`. All curated names, domains, tags, descriptions, use cases, triggers, related skills and raw/blob URLs matched. Verified balanced HTML in the generated shell and in all 20 rendered skill bodies. Parsed the embedded CSS and confirmed it imports no assets.
- Exercised the **generated** JavaScript with Node's VM, a small DOM fixture and simulated GitHub responses. Checked both languages across 40 dialog renders, all raw copy/download contents, keyboard events, debounce, fuzzy matches in both scripts, escaped highlights, hidden-field snippets, combined filters and the empty state. Simulated opt-in loading, offline errors, HTTP 403, retry, empty lists, multiple pages and escaped issue titles. Checked that response bodies and credentials are excluded from stored queue state.
- End-to-end checker tests used temporary SKILL.md files inside this workspace. Two valid drafts passed, including Chinese headings and a folded description. Seven invalid drafts failed, including headings hidden in code fences and a comment-only verification section. Parsed the issue template YAML and checked the required fields, eight domain choices and labels.
- Ran `bash -n` on both shell scripts. Ran `./install.sh list`, then installed and reinstalled two complete skills into a disposable directory inside this checkout and compared every installed file with its source. Ran `git diff --check`.
- Split the mail patch, extracted both diffs with Git, and applied them to disposable copies of the base files under this workspace. All delivered files matched the working tree byte-for-byte.
- The **54/54** figure is the supplied routing run from **2026-12-07**. Testing exercised the site’s rendering of those results. Visual browser inspection, a new model routing run and a live GitHub API request remain unverified.

## Maintainer follow-up and scope

- Do the repository labels in CONTRIBUTING.md already exist? GitHub applies template labels only when those labels exist. The status guide is fully usable offline regardless.
- Who should pick up new proposals and confirm publication? The workflow leaves assignment and turnaround to the research group.
- The current design uses GitHub Issues for submissions, public status labels for review and local validation for drafts. It adds no account system, upload backend or analytics.
- The fixed selection and benchmark inputs were carried over verbatim. The live checkout, private library and public skill mirror were outside the edit scope. No third-party repository was fetched, scraped or mirrored.

## 2026-12-13 · 总览首屏与列表层级简化

基线为已发布的 `main` 提交 `16b16a38db5092750fe7aa22c5b1b503213f4021`。总览首屏按「科研技能共享库 → 任务搜索 → 一句操作提示」阅读。输入「精读一篇论文」或 “read a paper” 后按回车，第一项结果均为论文精读技能。空搜索进入完整目录。原先的示例和入门入口移至最近更新下方，统计移至总览末尾。

### 3 秒测试

按首次访问的场景走查首屏，预期访客能回答「这里帮我按科研任务找操作步骤」「先把我要做的事输进搜索框」。占位文字给出了可实际搜到的任务。看完这三秒，访客还不能回答库里有几个技能、基准通过几例、完整安装命令是什么。这些答案分别放在总览下方、路由基准和技能详情。此项为设计走查，未招募真实访客计时。

### 改前与改后

| 指标 | 已发布版本 | 本次版本 |
| --- | ---: | ---: |
| 首屏主视觉中并列的内容区 | 2，左侧介绍与右侧示例卡 | 1，纵向搜索区 |
| 主视觉中可选择的独立动作 | 3，浏览、入门、打开示例 | 1，提交任务搜索 |
| 页面颜色，浅色主题 / 两套主题合计 | 37 / 48 | 7 / 13 |
| 全页字号层级 | 17 | 5 |
| 实心主动作数，总览 / 审核台 / 六页峰值 | 2 / 3 / 3 | 1 / 0 / 1 |
| 内联 CSS 源文件 | 172 行，12,789 字节 | 119 行，7,743 字节 |

计数以相同的模板与样式口径复核。主视觉按导航下方的首要内容区计，输入框与其提交按钮合计为一次搜索。统计及领域区在旧版紧随 hero，新版 hero 的最小高度为小视口高度扣除页眉高度。主动作按实心 CTA 数，语言选中态与筛选标签单独处理。颜色按 CSS 的不同十六进制色值计，含半透明遮罩；每个新主题只有墨绿与灰阶。字号按显式尺寸或响应式公式去重，排除继承值。五级分别为说明 14、正文 16、小标题或搜索输入 20、区标题 26、页标题 32–48 CSS 像素（默认根字号 16）。CSS 行数减少 31%，字节减少 39%。

### 功能逐项自查

**页面功能清单已在产物与 DOM 回归范围内逐项自查通过。** 检查直接运行生成的单文件 HTML，范围如下。

| 功能 | 核验结果 |
| --- | --- |
| 六页导航 | 总览、按域浏览、全部技能、路由基准、使用指南、审核台均可切换，当前页标记正确。直接进入 `#guide`、历史前进与后退均通过。 |
| 总览与列表 | 8 个域入口、5 项最近更新、完整精选列表、2 个署名外部推荐及 5 项统计均保留。20 条精选记录在两种语言下均只显示任务名称、一句用途和可点标签。 |
| 双语模糊搜索及路由 | 逐条比较 54 个原始请求和 6 条补充查询的结果顺序、分数、命中字段与高亮区间，均与基线一致。域、类别、标签、延迟搜索、清除、空态与恢复均通过。匹配依据移入详情折叠项。基准页展示的 54/54 来自既有路由记录。 |
| 技能详情 | 20 个技能 × 2 种语言核对使用卡、原始触发语、相关技能、标签、两条安装命令及源码链接。全文复制和下载内容逐字比对。长文滚动提示在有余量、到底、展开后新增余量和内容不足一屏四种状态下均按预期切换。 |
| 投稿与审核 | 三处投稿入口指向原 Issue Form。已有投稿检查器接受英文及中文草稿，拒绝 7 个无效草稿。审核台默认折叠，保留五个生命周期状态和六项审核标准。通过模拟响应验证按需加载、离线失败重试、空队列、分页、去重与排除 PR。 |
| 使用指南 | 三步入门、示例提示及复制、六页导览、FAQ、术语表、投稿和维护入口均保留。折叠项默认关闭，可单独展开。 |
| 语言与键盘 | 259 个界面键均有中英文及一致的占位参数，静态标签、无障碍名称、占位文字均按所选语言渲染。两种语言偏好均可恢复。`/` 聚焦搜索，Esc 清空输入，跳到正文保留当前页。主内容的键盘焦点改为当前标题周围 1px 细框。 |
| 离线与公开资产 | CSS、JS、文档均内联。公开产物通过私人路径与凭据扫描。`skills.json`、`llms.txt`、`install.sh`、既有 TSV / JSON 数据及技能正文与基线相同。临时目录安装的论文精读技能与镜像逐文件相同。 |

### 验证记录与验收边界

- 两次执行 `python3 tools/build_share_page.py --from-published`，HTML 输出逐字节一致，生成的索引与已发布 `skills.json` 逐字节一致。工作机上的 `skills-library-curation` 已有后续源文档更新，因此此次重建读取已发布快照。常规发布仍可从技能库生成。
- `python3 tools/check_share_page.py`、全部仓库 JS 及抽取内联 JS 的 `node --check`、直接调用 `tools/submit_check.py` 的冒烟、两个 shell 脚本的语法检查及 `git diff --check` 均通过。
- jsdom 执行生成页的交互回归，控制台错误为 0。对话框原生方法、布局尺寸、剪贴板与 GitHub 响应由测试替身提供。另用静态排版核对 1440 × 900 和 390 × 844 的标题、搜索和提示顺序，并校验两个主题的文字配色，所测对比度最低为 5.84∶1。
- **原生浏览器验收仍待完成。** Chromium 和 Firefox 均在沙箱内启动失败，Chromium 沙箱外运行申请被自动审批拒绝。真实浏览器控制台、Tab 焦点圈定、原生 Esc 关窗和触屏滚动尚不能签字。此次审核队列使用模拟响应。
- **已有 pytest 套件未全绿。** 完整运行 33 项，31 项通过，2 项 LibreOffice 集成失败。宿主缺少 Calc，按该测试自带的条件重跑得到 31 通过、1 跳过、1 失败。剩余失败为 `test_render_all_slides`，`soffice` 在此环境导出 PDF 失败。沙箱外重跑申请同样被自动审批拒绝。测试源码原样保留。

### 文件与提交

| 文件 | 改动 |
| --- | --- |
| `index.html` | 可直接打开的单文件站点 |
| `tools/page/site.html` | 总览搜索、次级入口、折叠结构及弹窗滚动区 |
| `tools/page/site.css` | 统一配色、字号、焦点、留白及响应式层级 |
| `tools/page/app.js` | 首页搜索接入目录、精简列表、详情匹配依据、滚动提示与键盘 |
| `tools/build_share_page.py` | 快照构建选项及新增界面的双语文案 |
| `CODEx_REPORT.md` | 本节量化、自查与实测限制 |

当前工作区的 `.git` 挂载为只读，暂存申请被自动审批拒绝。上述六个文件在基于同一提交的独立检出中提交。可移交的增量 Git bundle 位于 `tools/_out/skills-lab-visual-refinement.bundle`，引用名为 `visual-refinement`。

上述六个文件与本节自查的实施提交为 `fd274b950919850207140a48014135ff947ea491`。其后仅追加这一行记录实施哈希，报告记录提交的完整哈希可由 `git bundle list-heads tools/_out/skills-lab-visual-refinement.bundle` 读取。
