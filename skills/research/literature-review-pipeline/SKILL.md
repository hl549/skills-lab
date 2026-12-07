---
name: literature-review-pipeline
description: Use when reviewing, auditing or enriching literature.
version: 2.0.0
metadata:
  aliases:
  - lit-search-pipeline
  - paper-digest-topics
  - lit-pool-triage
  - abstract-backfill
  - lit-fulltext-enrich
---


# Literature review pipeline

## Shared record and implementation core

All five variants use `scripts/records.py`: normalize DOI case/prefix on **both** sides of every join; prefer DOI over provider IDs; reject keyless records. Pool inputs may be a list or an explicit `kept`/`results`/`papers`/`works` list. Never treat an unknown shape as an empty successful search. Keep original IDs as aliases. Store records, checkpoints and profile data in a task workdir, outside this skill.

Record contract: `record_id`, `id`, `doi`, `title`, `authors`, `date`, `journal`, `url`, `source_tags`, `abstract`, `abstract_source`, `retrieved_at`, `score`, `reason`, `forced_keep`, `evidence_base`, `coverage`, `claims`. Evidence base is `metadata-only`, `abstract-only`, `partial-full-text` or `full-text`. Each claim needs text/value/units, source URL/DOI, exact passage, page/section and status (supported/unverified). Coverage records the actual pages, sections and character spans read, plus omissions; it cannot be inferred from a PDF download. Preserve retrieval failures separately from absent abstracts.

Preflight: Python 3.10+, stdlib retrieval helpers; pin `openpyxl==3.1.5` for Excel. `pdftotext` is optional for full text. Set `PAPER_WORKDIR` to an absolute task directory; copy the non-secret [profiles](examples/profiles.json) and [config](examples/config.json) there, plus [the extraction prompt](examples/extraction-prompt.txt) as `extraction-prompt.txt`, then configure the user's topic. Resolve helper paths from this skill root and run `--help`. Model stages require an explicitly selected `LMSTUDIO_BASE` and `LMSTUDIO_MODEL`; probe the actual service/schema first, do not assume a local model or send to a cloud model without task authorization. Model/provider execution is unverified (2026-10-28).

The original paper-digest helpers were copied and adapted; [provenance hashes](references/helper-provenance.json) record the original `sha256` (unchanged) and the adapted `bundled_sha256` for each of eight helpers. From this skill root, verify the bundle before running it:

```bash
python3 -c 'import hashlib,json,pathlib; rows=json.loads(pathlib.Path("references/helper-provenance.json").read_text()); bad=[r["bundled"] for r in rows if hashlib.sha256(pathlib.Path(r["bundled"]).read_bytes()).hexdigest()!=r.get("bundled_sha256")]; print("FAIL: "+", ".join(bad) if bad else f"PASS: {len(rows)}/{len(rows)} bundled hashes match"); raise SystemExit(bool(bad))'
```

Core commands and bounded retrieval limitations are in [pipeline stages](references/pipeline-stages.md). Set `OPENALEX_API_KEY`/`S2_API_KEY` in the environment if required by the provider; never store credentials in profiles. Errors or page caps make a run incomplete, not a no-results answer.

Shared sequence: resolve topic/seeds → retrieve → merge → relevance review → optional narrowing → recover abstracts → extract supported fields → verify → export. Save input hashes, command/version, profile/rubric and expected IDs for each stage. A changed source/rubric/model invalidates its checkpoint; a retry must not append duplicate IDs. Before any deliverable, assert unique IDs equal expected IDs and report missing/unscored records. Reopen XLSX rows, years, actual hyperlink targets and evidence columns; render PDF/pages when requested. Factual review uses artifact-review and source passages, not reviewer consensus alone. Scheduling and sending are separate opt-in actions.

## Named variants and triggers

### lit-search-pipeline — one-off seed / 文献检索流水线

“Seed DOI/title/arXiv + topic → related papers + Excel.” Resolve title searches against author/year before adoption. Build a per-topic profile from the user's Chinese/English brief, verify journal ISSNs from source records (`issn` array, `issn_l` linking ISSN), and search each journal separately with cursor pagination. Expand cites and refs with bounded depth; retain path/depth provenance. Use a broad date range for a review, preserve seeds/classics even if outside it, then merge and semantically score. Export Articles (No./Title/Journal/Year/Web Link) and requested tables/conclusions; derive year from ISO `date` when needed.

### paper-digest-topics — recurring topic digest

“Monitor papers / add journals / 搜索主题论文.” Reuse the same profile and filtering core with a short rolling lookback, overlap and stable-ID deduplication. Run and inspect one foreground cycle first. A seven-day or longer lookback can catch weekly issues but does not guarantee coverage. Configure timezone, delivery and schedule only when requested. Persist delivered IDs only after confirmed delivery; preserve last successful state on error. Chinese briefs and English tables are available defaults, not mandatory language choices.

### lit-pool-triage — narrow an existing pool

“太多了 / 减少一半 / 50–100 篇 / focus on X.” Rerank using the **new central question**, not the old generic score. Use the [rerank template](templates/rerank_template.py), set the question/rubric and forced seed/classic DOIs; a citation-count bonus is configurable, not a relevance fact. Typical preference: target 80 within 50–100; never pad with irrelevant papers. Report shortages, forced additions and the cutoff. Preserve existing extraction checkpoints; cancel only the identified obsolete task if needed. Put focus columns first and include a source-backed mechanism/quantitative-summary sheet.

### abstract-backfill — fill abstract stubs

“Missing abstract / 摘要补齐.” Run `scripts/abstract_backfill.py pool.json --out filled.json --local-dir WORKDIR`. Before any network call, reconstruct `abstract_inverted_index` dictionaries (`word: [positions]`, ordered by position) from the input record and saved local OpenAlex candidates; strip a leading literal `Abstract`. Accept `display_name` as the saved title and retain normalized DOI/title identity checks. Local recovery records `abstract_source=local-openalex`; a recovered record needs no network lookup. Then try OpenAlex, Crossref, Semantic Scholar batch and single lookup for remaining stubs. S2 batching is **POST** with JSON `ids`, `fields` in the query; HTTP/JSON errors are distinct from null abstracts. Exact normalized DOI plus normalized title must match; ambiguous titles/authors require manual review. Never use keyword overlap in the abstract as identity proof. Each record saves attempted sources/error/mismatch/absent states; old classics may legitimately remain missing.

### lit-fulltext-enrich — enrich an existing deliverable

“读正文填空白 / contribution notes / verify abstract claims.” Follow [OA ladder](references/open-access-ladder.md), validate status, MIME and `%PDF` bytes, and preserve the downloaded artifact hash. Read the actual methods/results passages needed. Head/tail excerpts are **partial-full-text**, with explicit omissions, even if the whole PDF was downloaded. Abstract-only rows stay within abstract support. Quantitative results and formulas need verbatim evidence/units; unknowns remain unknown. Join by normalized DOI, add Contributions and Notes sheets plus evidence-base/coverage columns. Audit any abstract-only violation and unsupported precision before delivery.
