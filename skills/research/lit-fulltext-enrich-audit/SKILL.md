---
name: lit-fulltext-enrich-audit
description: Use when a lit table needs full-text evidence.
---

# Lit table: full-text enrichment + dual-audit resolution

Class: given a triaged paper pool with abstract-only extracted fields and a
dual-cloud audit, produce an evidence-tiered deliverable where key papers
have full-text support. Validated 2026-11 on a 75-paper bubbly-flow run
(35/75 upgraded to partial-full-text; 34 OA PDFs fetched).

## When to use
- User says "full text 是需要的" / "verify these against the paper" on an existing lit table.
- A dual-cloud audit flagged `invented_or_unsupported` / `off_topic` and the table must ship anyway.

## 1. Fetch full text (OA ladder; validated yield 34/75 ≈ 45% PDF)
1. BEFORE network: check the project's local `reference/` / docs dir for seed
   classics — local `pdftotext -layout` beats the ladder (in the validation
   run the seed DOI was only available locally).
2. Ladder order per DOI: OpenAlex work `locations[].pdf_url` → Semantic
   Scholar `GET /graph/v1/paper/DOI:<enc>?fields=openAccessPdf` → Unpaywall
   v2 `?email=<contact>`, inspect `oa_locations`. 4-way parallelism safe.
3. Download gate: HTTP 200 + `%PDF` magic bytes + body ≥ 2048 B; verify each
   with `pdfinfo` (page count). HTML-only OA = keep, but stays below full-text tier.
4. Expect 20–40% of 2016+ papers to yield OA; paywalled ones stay
   abstract-only and the table must say so per row (evidence_base column).

## 2. Recheck (abstract-only → partial-full-text)
- `pdftotext -layout` each PDF; feed first ~60k chars (front matter → early
  results) to the local LLM with `reasoning_effort: low` in the payload
  (mechanical transcription; xhigh is 5–10× slower with no quality gain —
  reserve xhigh for triage/rerank judgment, not extraction).
- Per-paper JSON contract:
  - CONFIRM/CORRECT each field: algorithm_family, core_assumptions,
    numerical_method, validation_performance, regime
  - `numeric_results`: verbatim values WITH units + context
  - `evidence_quotes`: 2–4 verbatim snippets ≤ 40 words each
  - `note_omissions`: what the excerpt likely misses
  - `chars_read` / `total_chars` → `evidence_base = partial-full-text` only
    for spans actually read. Head/tail excerpts are partial, never full.
- Strip `CONFIRM:` / `CORRECT:` prefixes when merging back.
- Output one JSONL row per record id; skip ids already present → re-running
  after a kill is a safe resume.

## 3. Dual-audit resolution (intersection rules, validated)
Verdict divergence (strict gpt FAIL vs deepseek MINOR_ISSUES) is normal;
resolve by intersection:
- off-topic by BOTH, or off-topic by one + invented by the other → drop
- invented_or_unsupported by BOTH → keep, flag `audit_unverified_label`
- single-auditor flag → `audit_unverified_gpt` / `audit_unverified_ds`
- regime_conflicts → `audit_regime_conflict` + detail text
Then the full-text recheck drops `audit_unverified_label` →
`audit_ft_verified` for flagged papers whose text supports the label.
Parse audit report lists with `ast.literal_eval` (Python repr, single
quotes), not `json.loads`.

## 4. Excel normalization
- LLM returns `validation_performance` as dict {what, result, so_what} and
  assumptions/quotes as lists — flatten to strings before `ws.append`
  (openpyxl raises on dict).
- Keep in-table columns: evidence_base, coverage %, audit_flags,
  numeric_results, evidence_quotes — provenance must be visible per row.

## Pitfalls (scripts in literature-review-pipeline)
- cite_graph.py `--directions` takes a comma list (`cites,refs`), NOT
  `both` — `both` is silently rejected → "frontier empty -> stop".
- OpenAlex defaults `since-year=2023`, dropping citation edges for
  pre-2023 seeds — pass `--since-year 2010` or earlier.
- Crossref refs for old DOIs are often year-only (no title) → weak evidence.
- filter_papers.py reads `p["journal"]` — copy OpenAlex `venue` → `journal`
  before triage.
