# OpenAlex + Semantic Scholar keyless retrieval (pool building)

Verified 2026-11-23 while building a 5000-cap pool (seed citation graph + 6 topic directions). Retrieval techniques for the literature-review-pipeline stages (merge_candidates / filter_papers inputs).

## OpenAlex: cursor paging requires a free API key

- Keyless requests get ONE page (max 200 rows). Any `cursor=` continuation returns **HTTP 401** with body `{"error":"API key required for cursor paging"}`.
- A free key ($1/day budget) is issued by `POST https://api.openalex.org/api-keys` with `{"email": ...}`; it works after the user clicks the emailed link. If no key is available, do NOT fight the cursor — use per-year slicing below or fall back to Semantic Scholar.
- `next_cursor` lives in **`meta.next_cursor`**, not top level (top level is `None` even when more pages exist).

## Keyless full retrieval: per-year slicing (no cursor)

Works for both `filter=` and `search=` queries when each year's slice is under 200 works (the per-page cap).

1. **Per-year counts**: `GET /works?...&group_by=publication_year`.
   - PITFALL: with small `per-page` (e.g. 1) the response returns only ONE (or a few) groups — silently partial. Use `per-page=200` to get all groups.
   - PITFALL: `select` cannot be combined with `group_by` (HTTP 400: "select does not work with group_by").
   - `group_by[].key` is a **string** year ("2026"), not an int.
   - `meta.count` is the total; the sum of group counts should match it.
2. **Fetch each year**: `GET /works?...&per-page=200&filter=...,publication_year:YYYY` (one page each). Compare the returned count to step 1; a year over 200 is capped — record it as truncated, not complete.
3. Rate limits: keyless requests share an IP pool; expect **429** under rapid fire. Backoff 20-30s (growing) usually clears it; if 429 persists, switch to Semantic Scholar (separate quota).
4. Query-string: keep `per-page` **hyphenated** — `urllib.parse.urlencode` rewrites it to `per_page` and the API returns 400. Build the query string manually (quote each value, `safe=","` for filter values).

## Full citation graph (keyless) via Semantic Scholar

`cite_graph.py` hard-caps `cites_per_seed` at 1-200 ("invalid traversal bounds" beyond). For a seed with hundreds of citations, fetch all citations via the S2 Graph API instead:

- `GET https://api.semanticscholar.org/graph/v1/paper/{DOI}/citations?fields=title,year,externalIds,abstract,venue,citationCount&limit=1000`
- Keyless works (rate-limited; backoff on 429). Paginate with the response's `next` token (`offset=<next>`).
- Shape: `data[].citingPaper` — may be **null**; use `it.get("citingPaper") or {}`.
- Filter by `citingPaper.year` client-side (no year filter on the endpoint).
- S2 indexing is slightly narrower than OpenAlex (observed: 514 vs 785 citing works for one seed) — report the gap, don't claim equivalence.
- Join back to the topic pool by normalized DOI; fall back to `pmid:` / `s2:<paperId>` keys when no DOI.

## OpenAlex response shape notes

- Keyless responses carry `meta.notice` describing the shared `$0.10` daily IP budget — read it once to understand rate-limit behavior.
- `primary_location.landing_page_url` is the stable landing page; `locations[].pdf_url` is the OA-ladder entry point.

## Pool sizing practice (user-confirmed)

- When the user wants an exhaustive "all systematic methods in field X" survey, set a large explicit pool cap (e.g. 5000) and fetch the near-full field: seed citation graph (full, keyless via S2) + per-direction topic queries (full, keyless via per-year slicing). Dedupe by normalized DOI; cap only matters when the field is huge. Small fields (e.g. badminton mechanics, ~1200 works 2016+) come in under the cap — that is "near-full field", report it as such, not as a shortfall.
- Already-triaged batches: keep their checkpoints; triage only the NEW candidates, then re-merge — do not re-score the whole pool on cap expansion.
