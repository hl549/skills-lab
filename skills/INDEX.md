# Callable skills library

Domain layer: [DOMAIN.md](DOMAIN.md) — research-workflow classification (lit/sim/fig/write/procure/deliver/platform/games/generic) used for auditing and the routing benchmark (`scripts/skill_bench.py` under skills-library-curation). Directory structure unchanged; domains are a management view only.

Execution date: 2026-10-28. **99 active skills; 13 shared umbrellas replace 33 original entries, plus external-agent-job-supervision and skills-library-curation.** Old names remain entry triggers under their umbrella, not separate directories. Read one SKILL.md first, then only the selected variant/reference.

Portability follows the audit vocabulary: **G** = generally portable procedure (dependencies/accounts still required); **M** = particular OS, hardware or external project; **H** = Hermes application/tool contract must be available. Ratings reflect the revised core. Optional examples do not imply that a service or platform was tested. `unverified (2026-10-28)` means the stated target check remains required.

Each active skill appears exactly once in the capability catalog, including the Hermes internal adapters. The quick-map may repeat catalog routes because it is a routing aid. Legacy aliases are listed only in their catalog row and select the named umbrella variant; they never bypass its shared validation.

## Routing quick-map

| Request type | Route |
|---|---|
| Find/monitor many papers, narrow a pool, fill abstracts or enrich an existing workbook | [literature-review-pipeline](research/literature-review-pipeline/SKILL.md) |
| Analyze one paper and its evidence | [paper-close-reading](research/paper-close-reading/SKILL.md) |
| Write a manuscript, design experiments, rebut or prepare submission | [research-paper-writing](research/research-paper-writing/SKILL.md) |
| Resolve arXiv metadata/citations | [arxiv](research/arxiv/SKILL.md) |
| Recover a blocked page or validate a download | [web-retrieval](research/web-retrieval/SKILL.md) |
| Build/edit an Excel file while preserving a template | [xlsx-workflows](productivity/xlsx-workflows/SKILL.md) |
| Create/explain/reconstruct slides | [presentation-workflows](productivity/presentation-workflows/SKILL.md) |
| Build or inspect a scientific plot | [scientific-figures](creative/scientific-figures/SKILL.md) |
| Check evidence and rendered deliverables | [artifact-review](productivity/artifact-review/SKILL.md) |
| Make a Chinese/bilingual PDF report | [cjk-pdf-reports](productivity/cjk-pdf-reports/SKILL.md) |
| Merge/split/fill a PDF without generative editing | [pdf](productivity/pdf/SKILL.md) |
| Edit a PDF page by a natural-language generative instruction | [nano-pdf](productivity/nano-pdf/SKILL.md) |
| Extract text/OCR with page coverage | [ocr-and-documents](productivity/ocr-and-documents/SKILL.md) |
| Turn documents/meetings into assigned actions | [evidence-to-actions](productivity/evidence-to-actions/SKILL.md) |
| Look up a current exact product price / resolve catalog links | [retail-price-lookup](productivity/retail-price-lookup/SKILL.md) |
| Choose exact product page variants for a workbook | [catalog-product-page-links](productivity/catalog-product-page-links/SKILL.md) |
| Send WeChat attachments or split a delivery envelope | [wechat-delivery](social-media/wechat-delivery/SKILL.md) |
| Delegate a requested coding task to an external CLI | [external-coding-agents](autonomous-ai-agents/external-coding-agents/SKILL.md) |
| Supervise a long external coding-agent job | [external-agent-job-supervision](autonomous-ai-agents/external-agent-job-supervision/SKILL.md) |
| Restructure, merge or audit the skills library | [skills-library-curation](productivity/skills-library-curation/SKILL.md) |
| Implement an issue and deliver a PR / manage CI and merge | [github-change-delivery](github/github-change-delivery/SKILL.md) |
| Review local changes before delivery | [requesting-code-review](software-development/requesting-code-review/SKILL.md) |
| Review a GitHub PR; publish only if requested | [github-code-review](github/github-code-review/SKILL.md) |
| Set up or diagnose GitHub authentication | [github-auth](github/github-auth/SKILL.md) |
| Build finished HTML or compare UI sketches | [html-design-workflows](creative/html-design-workflows/SKILL.md) |
| Natural prose editing without altering facts | [humanizer](creative/humanizer/SKILL.md) |
| Create a plan without executing | [plan](software-development/plan/SKILL.md) |
| Evaluate game decisions/probabilities or search agents | [board-game-analysis](research/board-game-analysis/SKILL.md) |
| Download/upload Hub artifacts with pinned revisions | [huggingface-hub](mlops/huggingface-hub/SKILL.md) |
| Read last-known location of an owned device on macOS | [findmy](apple/findmy/SKILL.md) |
| Archive/recover chat data with immutable snapshots | [chat-history-archiving](productivity/chat-history-archiving/SKILL.md) |
| Operate Hermes itself or its gateway/model/desktop | [hermes-agent](autonomous-ai-agents/hermes-agent/SKILL.md) |

## Capability catalog

### Apple

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [apple-notes](apple/apple-notes/SKILL.md) | Managing Apple Notes | Notes; Apple; macOS | M |
| [apple-reminders](apple/apple-reminders/SKILL.md) | Managing Apple Reminders | Reminders; tasks; todo | M |
| [findmy](apple/findmy/SKILL.md) | Checking an owned device in macOS Find My | owned-device location; Find My; timestamped last-known observation | M |
| [imessage](apple/imessage/SKILL.md) | Reading or sending Apple messages | iMessage; SMS; messaging | M |

### Autonomous Ai Agents

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [computer-use](autonomous-ai-agents/computer-use/SKILL.md) | Operating a desktop UI | desktop UI; screenshot-action-observe | H |
| [external-agent-job-supervision](autonomous-ai-agents/external-agent-job-supervision/SKILL.md) | Supervising a long external coding-agent job | background job; snapshots; external-write allow-list | H |
| [external-coding-agents](autonomous-ai-agents/external-coding-agents/SKILL.md) | Running Claude Code, Codex or OpenCode workers | Claude Code; Codex; OpenCode worker; aliases: `claude-code`, `codex`, `opencode` | G |
| [merge-reconciler](autonomous-ai-agents/merge-reconciler/SKILL.md) | Reconciling conflicting agent changes | Multi-Agent; Git; Merge-Conflict | H |
| [repo-selfserve-english](autonomous-ai-agents/repo-selfserve-english/SKILL.md) | Making a repository usable in English | repo selfserve english | G |

### Creative

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [architecture-diagram](creative/architecture-diagram/SKILL.md) | Drawing system architecture as SVG | architecture; diagrams; SVG | H |
| [ascii-art](creative/ascii-art/SKILL.md) | Creating text banners or ASCII art | ASCII; Art; Banners | G |
| [ascii-video](creative/ascii-video/SKILL.md) | Converting media into an ASCII animation | ASCII; Video; FFmpeg | G |
| [baoyu-infographic](creative/baoyu-infographic/SKILL.md) | Making an infographic | infographic; visual-summary; creative | H |
| [comfyui](creative/comfyui/SKILL.md) | Generating media with ComfyUI workflows | comfyui; image-generation; stable-diffusion | M |
| [design-md](creative/design-md/SKILL.md) | Authoring a DESIGN.md token specification | design; design-system; tokens | G |
| [excalidraw](creative/excalidraw/SKILL.md) | Creating an editable Excalidraw diagram | Excalidraw; Diagrams; Flowcharts | G |
| [html-design-workflows](creative/html-design-workflows/SKILL.md) | Designing HTML or comparing UI sketches | HTML design; Claude design; sketch; compare UI variants; aliases: `claude-design`, `sketch` | G |
| [humanizer](creative/humanizer/SKILL.md) | Editing prose for a natural voice | humanize; de-AI; match voice | G |
| [manim-video](creative/manim-video/SKILL.md) | Creating mathematical explainer videos | Manim; Animation; Math | G |
| [p5js](creative/p5js/SKILL.md) | Making seeded p5.js art | creative-coding; generative-art; p5js | H |
| [popular-web-designs](creative/popular-web-designs/SKILL.md) | Applying a bundled website design reference | popular web designs | H |
| [pretext](creative/pretext/SKILL.md) | Building text-layout browser demonstrations | creative-coding; typography; pretext | G |
| [scientific-figures](creative/scientific-figures/SKILL.md) | Creating or checking scientific plots and diagrams | Matplotlib; scientific plot; font/overlap QA; aliases: `matplotlib-figures`, `matplotlib-plot-qa` | G |
| [songwriting-and-ai-music](creative/songwriting-and-ai-music/SKILL.md) | Writing lyrics or generating music | songwriting and ai music | G |
| [touchdesigner-mcp](creative/touchdesigner-mcp/SKILL.md) | Controlling TouchDesigner through MCP | TouchDesigner; MCP; twozero | H |

### Devops

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [sdlc-review](devops/sdlc-review/SKILL.md) | Reviewing a development handoff | kanban; review; quality | H |

### Email

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [email-inbox-triage](email/email-inbox-triage/SKILL.md) | Prioritizing email and drafting replies | Email; Inbox; Triage | G |
| [himalaya](email/himalaya/SKILL.md) | Reading or composing email with Himalaya | Email; IMAP; SMTP | G |

### Finance

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [a-share-market-data](finance/a-share-market-data/SKILL.md) | Retrieving Chinese A-share market data | CN A-share quotes; K-lines; screening | G |

### Github

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [codebase-inspection](github/codebase-inspection/SKILL.md) | Measuring repository code composition | LOC; Code Analysis; pygount | G |
| [github-auth](github/github-auth/SKILL.md) | Configuring or diagnosing GitHub auth | login; token; SSH; read/write permission | G |
| [github-change-delivery](github/github-change-delivery/SKILL.md) | Delivering a GitHub issue, branch or pull request | issue-to-PR; PR workflow; CI and merge; aliases: `github-issue-to-pr`, `github-pr-workflow` | G |
| [github-code-review](github/github-code-review/SKILL.md) | Reviewing a GitHub pull request | review GitHub PR; inline findings | G |
| [github-issues](github/github-issues/SKILL.md) | Managing GitHub issues | GitHub; Issues; Project-Management | G |
| [github-repo-management](github/github-repo-management/SKILL.md) | Managing GitHub repositories | GitHub; Repositories; Git | G |

### Image Processing

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [image-processing](image-processing/SKILL.md) | Inspecting or transforming image files | image processing | H |

### Media

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [gif-search](media/gif-search/SKILL.md) | Finding and downloading GIFs | GIF; Media; Search | G |
| [songsee](media/songsee/SKILL.md) | Visualizing audio with songsee | Audio; Visualization; Spectrogram | G |
| [youtube-content](media/youtube-content/SKILL.md) | Extracting or summarizing a video transcript | YouTube; Video; Transcripts | G |

### Mlops

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [evaluating-llms-harness](mlops/evaluation/evaluating-llms-harness/SKILL.md) | Benchmarking language models | evaluating llms harness | G |
| [weights-and-biases](mlops/evaluation/weights-and-biases/SKILL.md) | Tracking ML experiments with W&B | MLOps; Weights And Biases; WandB | G |
| [huggingface-hub](mlops/huggingface-hub/SKILL.md) | Finding or transferring Hugging Face Hub artifacts | HF repository; revision-pinned download; scoped upload | G |
| [llama-cpp](mlops/inference/llama-cpp/SKILL.md) | Running local GGUF model inference | llama.cpp; GGUF; Quantization | G |
| [serving-llms-vllm](mlops/inference/serving-llms-vllm/SKILL.md) | Serving language models with vLLM | vLLM; Inference Serving; PagedAttention | M |

### Note Taking

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [obsidian](note-taking/obsidian/SKILL.md) | Managing an Obsidian Markdown vault | Obsidian; Notes; Markdown | H |

### Productivity

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [airtable](productivity/airtable/SKILL.md) | Reading or updating Airtable records | Airtable; Productivity; Database | H |
| [artifact-review](productivity/artifact-review/SKILL.md) | Auditing facts or visuals in a deliverable | report review; dual-model audit; visual deliverable verification; aliases: `report-review`, `dual-model-audit`, `visual-deliverable-verification` | G |
| [box](productivity/box/SKILL.md) | Managing files in Box | Box; Productivity; Cloud Storage | H |
| [catalog-product-page-links](productivity/catalog-product-page-links/SKILL.md) | Adding exact product-page links to a catalog | product sitemap; exact variant links | G |
| [chat-history-archiving](productivity/chat-history-archiving/SKILL.md) | Archiving or recovering chat history | state.db backup; archive recovery; verified cleanup | G |
| [cjk-pdf-reports](productivity/cjk-pdf-reports/SKILL.md) | Creating Chinese or bilingual PDF reports | Chinese PDF; CJK glyphs; 中文报告; aliases: `cjk-pdf-report`, `cjk-pdf-reports` | G |
| [docx](productivity/docx/SKILL.md) | Creating or editing Word documents | word; docx; documents | G |
| [evidence-to-actions](productivity/evidence-to-actions/SKILL.md) | Turning documents or meeting notes into actions | meeting actions; document action items; aliases: `document-to-action-items`, `meeting-action-items` | G |
| [google-workspace](productivity/google-workspace/SKILL.md) | Working with Google Workspace data | Google; Gmail; Calendar | H |
| [lab-equipment-procurement](productivity/lab-equipment-procurement/SKILL.md) | Comparing laboratory equipment purchases | Procurement; Lab-Equipment; UK | H |
| [maps](productivity/maps/SKILL.md) | Geocoding, finding places or planning routes | maps; geocoding; places | G |
| [nano-pdf](productivity/nano-pdf/SKILL.md) | Editing PDF page images with natural language | natural-language PDF edit; generative page edit | G |
| [notion](productivity/notion/SKILL.md) | Reading or updating Notion pages and data sources | notion | G |
| [ocr-and-documents](productivity/ocr-and-documents/SKILL.md) | Extracting text from documents or scans | OCR; scanned PDF; per-page text extraction | G |
| [pdf](productivity/pdf/SKILL.md) | Creating or manipulating PDF files | split/merge PDF; forms; watermark; deterministic PDF edit | H |
| [presentation-workflows](productivity/presentation-workflows/SKILL.md) | Building, editing or reconstructing slide decks | PowerPoint; explainer slides; reconstruct photographed slides; aliases: `powerpoint`, `explainer-slide-decks`, `slide-deck-reconstruction` | G |
| [product-price-monitor](productivity/product-price-monitor/SKILL.md) | Monitoring a price against a target | Prices; Availability; Shopping | H |
| [retail-price-lookup](productivity/retail-price-lookup/SKILL.md) | Checking an exact item’s live retail price | exact live SKU price; VAT/stock | G |
| [session-librarian](productivity/session-librarian/SKILL.md) | Organizing agent conversation sessions | Sessions; Organization; Cleanup | H |
| [skills-library-curation](productivity/skills-library-curation/SKILL.md) | Restructuring, merging or auditing the skills library | library audit; skill merges; restructure; INDEX regeneration | H |
| [teams-meeting-pipeline](productivity/teams-meeting-pipeline/SKILL.md) | Operating a Teams transcript pipeline | Teams; Microsoft Graph; Meetings | H |
| [weekly-review-planning](productivity/weekly-review-planning/SKILL.md) | Reviewing commitments and planning a week | Weekly-Review; Planning; Tasks | G |
| [xlsx-workflows](productivity/xlsx-workflows/SKILL.md) | Creating, editing or checking Excel workbooks | create/edit XLSX; preserve Excel styles; workbook; aliases: `xlsx`, `xlsx-workbook-builder`, `xlsx-style-preserving` | G |

### Research

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [arxiv](research/arxiv/SKILL.md) | Searching arXiv or resolving paper metadata | arXiv search; metadata; BibTeX | G |
| [blogwatcher](research/blogwatcher/SKILL.md) | Monitoring RSS or blog updates | RSS; Blogs; Feed-Reader | G |
| [board-game-analysis](research/board-game-analysis/SKILL.md) | Analyzing game probabilities or building game AI | game EV; probability; MCTS agent; aliases: `board-game-probability-analysis`, `board-game-ai-agent` | G |
| [bubble-plume-sim](research/bubble-plume-sim/SKILL.md) | Operating or estimating bubble-plume simulations | bubble plume sim | M |
| [competitor-news-monitor](research/competitor-news-monitor/SKILL.md) | Monitoring news about named companies | Competitors; News; Market-Research | H |
| [grounded-citations](research/grounded-citations/SKILL.md) | Grounding claims in traceable citations | Research; Citations; Grounding | G |
| [literature-review-pipeline](research/literature-review-pipeline/SKILL.md) | Reviewing, monitoring or enriching literature | seed papers; recurring digest; narrow pool; abstract backfill; enrich full text; aliases: `lit-search-pipeline`, `paper-digest-topics`, `lit-pool-triage`, `abstract-backfill`, `lit-fulltext-enrich` | G |
| [llm-wiki](research/llm-wiki/SKILL.md) | Building a source-backed knowledge wiki | wiki; knowledge-base; research | G |
| [monte-carlo-verification](research/monte-carlo-verification/SKILL.md) | Verifying expected-value claims via simulation | monte-carlo; numpy; simulation | G |
| [numerical-engine-inplace-opt](research/numerical-engine-inplace-opt/SKILL.md) | Optimizing a numerical engine in place; A/B-gated | numerical engine inplace opt | M |
| [paper-close-reading](research/paper-close-reading/SKILL.md) | Closely analyzing one research paper | read one paper deeply; claim ledger | G |
| [research-paper-writing](research/research-paper-writing/SKILL.md) | Developing or revising a research paper | manuscript; experiments; rebuttal; submission | G |
| [scotland-yard-sim](research/scotland-yard-sim/SKILL.md) | Operating a Scotland Yard simulator | monte-carlo; board-game; simulation | M |
| [web-retrieval](research/web-retrieval/SKILL.md) | Finding sources or recovering blocked pages | blocked page; web search; retrieve HTML/PDF; aliases: `headless-web-retrieval`, `blocked-page-recovery` | G |

### Smart Home

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [openhue](smart-home/openhue/SKILL.md) | Controlling Philips Hue lights | Smart-Home; Hue; Lights | M |

### Social Media

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [wechat-delivery](social-media/wechat-delivery/SKILL.md) | Preparing WeChat batches or fixing failed sends | Weixin pre-send gate; WeChat media fallback; aliases: `weixin-presend-gate`, `weixin-media-fallback` | G |
| [xurl](social-media/xurl/SKILL.md) | Accessing X through the xurl CLI | twitter; x; social-media | H |

### Software Development

| Skill | Capability | Primary triggers | Portability |
|---|---|---|---|
| [dogfood](software-development/dogfood/SKILL.md) | Exploring a web app for usability defects | qa; testing; browser | H |
| [hermes-agent-skill-authoring](software-development/hermes-agent-skill-authoring/SKILL.md) | Authoring skills for the Hermes repository | skills; authoring; hermes-agent | H |
| [node-inspect-debugger](software-development/node-inspect-debugger/SKILL.md) | Debugging Node.js with its inspector | Node breakpoint; inspector; random debug port | G |
| [plan](software-development/plan/SKILL.md) | Explicitly asked for a plan without execution | plan only; no implementation | H |
| [python-debugpy](software-development/python-debugpy/SKILL.md) | Debugging Python or pytest interactively | Python breakpoint; pdb; pytest --pdb; DAP | G |
| [requesting-code-review](software-development/requesting-code-review/SKILL.md) | Reviewing changes before delivery | review my changes; pre-commit checks | G |
| [simplify-code](software-development/simplify-code/SKILL.md) | Simplifying recently changed code | code-review; cleanup; refactor | G |
| [spike](software-development/spike/SKILL.md) | Testing an idea in a disposable experiment | spike; prototype; experiment | H |
| [systematic-debugging](software-development/systematic-debugging/SKILL.md) | Diagnosing a reproducible software defect | debugging; troubleshooting; problem-solving | H |
| [test-driven-development](software-development/test-driven-development/SKILL.md) | Developing behavior with regression tests | test driven development | G |

### Hermes internal adapters

These catalog entries remain callable only for an actual Hermes task; they require the Hermes runtime.

| Skill | Capability / primary triggers | Portability | Category |
|---|---|---|---|
| [hermes-agent](autonomous-ai-agents/hermes-agent/SKILL.md) | working with hermes agent; hermes; setup; configuration | H | category: hermes-internal |
| [hermes-messaging-gateway](autonomous-ai-agents/hermes-messaging-gateway/SKILL.md) | configuring Hermes messaging gateways; hermes messaging gateway | H | category: hermes-internal |
| [hermes-model-routing](autonomous-ai-agents/hermes-model-routing/SKILL.md) | inspecting or changing Hermes model routing; hermes model routing | H | category: hermes-internal |
| [inspecting-hermes-desktop-dom](software-development/inspecting-hermes-desktop-dom/SKILL.md) | inspecting the Hermes desktop DOM; desktop; electron; cdp | H | category: hermes-internal |

## Scope and ambiguity rules

Prefer the narrow capability when the request names its artifact or platform. Route only to available adapters; do not translate a Hermes command into an invented generic API. For overlapping stages, let one skill own the deliverable and call the other for its specific check (for example literature → XLSX export → artifact review). Resolve missing destination/identity only when necessary; output creation does not itself authorize external sending, publishing or deletion.

The detailed change ledger is [MANIFEST.md](../MANIFEST.md); verification evidence and remaining environment limits are recorded in the appended execution result in [audit_report.md](../audit_report.md).
