---
name: openalex-bulk-retrieval
description: Fetch papers from OpenAlex/S2 without API keys.
version: 1.0.0
metadata:
  aliases:
  - keyless-openalex
  - keyless-s2-citations
  - openalex-year-slice
---

# Bulk retrieval from OpenAlex / Semantic Scholar with NO API keys

Use this when you need a large corpus (a seed's citing works, a topic pool, or a whole
sub-field) and you do **not** have `OPENALEX_API_KEY` / `S2_API_KEY`. With keys, normal
cursor pagination works fine — this skill is specifically the **keyless** path, where the
shared public pool rate-limits hard (HTTP 429) and OpenAlex **rejects cursor pagination
with HTTP 401**. Do not assume you can just page `cursor=` forward without a key.

## Verified technique (2026-11)

### 1. OpenAlex: year-sliced paging (the keyless workhorse)
Keyless OpenAlex gives **200 rows per single page** and no cursor. Fetch the whole corpus by
slicing by publication year:

1. Get per-year counts: `GET /works?filter=...&per-page=200&group_by=publication_year`.
   - `group_by` returns `[{key:"2024", count:83}, ...]`; **`key` is a string — `int()` it**.
   - The total you want is the sum of per-year counts (matches `meta.count`).
2. For each year, fetch one page: `GET /works?filter=<base>,publication_year:<Y>&per-page=200&select=id,doi,title,publication_year,cited_by_count,abstract_inverted_index,authorships`.
   - Each slice is ≤200, so a single (keyless-safe) page covers it. No cursor needed.
3. Concatenate, dedup by `id`.

**Hard constraints that each cost a debug cycle:**
- `select` + `group_by` in the same request → `400 "select does not work with group_by"` — drop `select` for the count call.
- `group_by` with `per-page=1` returns only a *subset* of years (sometimes just one). Request `per-page=200` on the group_by call to get the full year list.
- Build query strings **by hand**; `urllib.parse.urlencode` rewrites `per-page` into `per_page` and the API silently mis-parses it. Use `param + "=" + urllib.parse.quote(str(value), safe=",")` per param and join with `&`.

### 2. Citation graphs (who cites the seed) — prefer Semantic Scholar keyless
`GET https://api.semanticscholar.org/graph/v1/paper/DOI:<doi>/citations?fields=externalIds,title,year,abstract,openAccessPdf&limit=1000`
works keyless at **1000 rows/page** — far simpler than OpenAlex's capped citing-works filter.
Its citing count usually runs *below* OpenAlex's `cited_by_count` (different index); that's
expected, note the gap rather than treating it as failure.

### 3. If a cursor IS available (keyed session), the parsing gotchas
- First request needs `cursor=*`; subsequent use the returned cursor value.
- `next_cursor` lives under **`meta.next_cursor`**, NOT top level.
- Cursor values are base64 with `=` padding — **URL-encode them** (`quote`) or the request 401s.

## Robustness
- **429 handling:** shared keyless pool rate-limits under load; exponential backoff often still fails. Run with **per-direction checkpoint files** on disk so a rerun after a cooldown skips finished slices instead of restarting.
- **Verify the seed before mass-fetch:** `GET /works/<W-id>?select=doi,title` to confirm the work ID is actually your seed paper — a wrong `W…` id silently fetches the *wrong* paper's entire citing graph.
- Abstracts: OpenAlex `abstract_inverted_index` must be reconstructed to plain text (`word:[positions]`, sort by position) — see the literature-review-pipeline `abstract_backfill` variant for that helper.

## Verification
- Sum of per-year counts == `meta.count` for the base filter.
- After merging, assert `unique id count == expected` and report the dedup delta.
- Spot-check 2–3 records' `doi`/`title` against the source UI before trusting the corpus.
- Do not claim exhaustive coverage: report the exact filters, year range, and any capped/failed slices.

## Related
- Full pipeline (seed→merge→triage→fulltext→audit→deliver): `literature-review-pipeline` (user-owned; the pipeline-specific lessons — `abstract_backfill` requires a dedup'd input, and helper scripts copied between workdirs carry hardcoded `output/fields_flagged.jsonl` paths you must re-point — belong there).
