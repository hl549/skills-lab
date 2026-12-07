# Open-access retrieval ladder

Contract reviewed 2026-10-28; availability/yields are unverified until each request succeeds.

1. Query OpenAlex by normalized DOI; confirm returned DOI/title and inspect locations for lawful PDF URLs. Use configured API credentials if required.
2. Query Semantic Scholar with `GET /graph/v1/paper/DOI:ENCODED_DOI?fields=title,externalIds,openAccessPdf`. Its batch contract is `POST /graph/v1/paper/batch?fields=title,externalIds,openAccessPdf` with `{"ids":["DOI:10.x/y"]}`. Failed attempts with other bodies do not establish endpoint deprecation. See the bundled abstract_backfill.py for the same POST contract.
3. Query Unpaywall's v2 DOI record with the user's actual contact email if authorized; inspect returned OA locations and identity. Missing copies or account/HTTP failures remain distinct.
4. Optionally use authenticated CORE or an appropriate arXiv/repository search. Discover their current endpoint/parameters and key requirements first. An empty search on one topic is not a universal domain limitation.
5. Accept inaccessible full text when no authorized copy is available. A browser may retrieve a permitted OA page; do not bypass access controls. Record source attempts, timestamps/status and whether a file is an archive/version.

For every download require successful HTTP status, expected PDF content type and `%PDF` bytes; parse page count, reopen/render and match title/DOI. A long HTML error page or a text character threshold cannot verify a PDF. Preserve SHA256 and a per-page extraction coverage map. Read the methods/results pages needed by each claim; head/tail truncation is partial coverage. No fixed retrieval yield is promised.
