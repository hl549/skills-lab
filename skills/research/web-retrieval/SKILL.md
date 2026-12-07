---
name: web-retrieval
description: Use when validating downloads or recovering blocked pages.
version: 2.0.0
metadata:
  aliases:
  - headless-web-retrieval
  - blocked-page-recovery
---


# Web retrieval

## Shared validated retrieval core

Discover available search, HTTP and browser capabilities first. Prefer a primary source with the correct edition/version; search snippets are leads, not evidence. Preflight Python 3.10+ (stdlib helpers), curl if using manual requests, and Poppler/OCR only for documents. Record URL, final URL, retrieval time, HTTP status, MIME/type, file hash, route and snapshot date.

1. Search exact names/model numbers plus “manual”, “rules pdf” or “spec sheet”. If no search tool exists, a public search HTML endpoint or authorized browser is an optional adapter; engine success varies by host/time. Do not claim one engine always works or another never does.
2. `python scripts/fetch_checked.py URL --out page.html --expect 'expected title'` checks status **and** target content before accepting. For a PDF use `--pdf` and independently parse its page count/text; 200, extension and byte size alone are insufficient. A failed request must not overwrite a previously good output. Bounded retries stop after at most three attempts; respect Retry-After and stop on access-denied responses.
3. When blocked, use authorized/public copies: official API/RSS/sitemap, Wayback, permitted archive copies, configured Jina adapter, or an available browser. `scripts/recover_page.py URL --json --out candidate.html --expect 'distinctive target phrase'` implements archive/Jina candidate retrieval. Its interstitial checks are heuristics; verify identity and the actual passage before citing. Never send source cookies/credentials to an unrelated relay.
4. Archives are **snapshots**, with a recorded date (or “date unknown”). A third-party live-render service may cache; label it as third-party retrieval, never promise freshness without evidence. For current prices/stock/news a dated copy is context, not a live quote. After two or three blocked routes, report unavailable content and use supported evidence; do not loop or bypass access controls.
5. For PDFs, check `%PDF`, parse and run `pdftotext -layout`. Empty text may indicate a scan; render/OCR with page provenance via ocr-and-documents. Compare actual page count and required sections, then cite only text read. Preserve input/output and response metadata for reproducibility.

## Variants and triggers

- **headless-web-retrieval** — “no search tool / headless research / find rulebook or manual”: start with capability discovery and exact primary-source search; quote specific numbers only from the fetched document, reconcile physical-edition differences.
- **blocked-page-recovery** — “403 / 429 / Cloudflare / paywall / deleted page”: start with the failure response and bounded fallback ladder. `curl` exit 0 alone is never a successful HTTP/content check. API/schema availability is unverified (2026-10-28) until probed on the target host; dated copies retain their provenance.
