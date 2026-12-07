---
name: notion
description: Use when reading or updating Notion pages and data.
version: 2.0.0
---


# Notion

Preflight a connected Notion tool or HTTP client and a scoped integration token (`NOTION_API_KEY` through the approved secret mechanism). Share the target page/database with the integration; 404 can mean absent access. Use an explicit `Notion-Version: 2025-09-03` baseline, inspect the current versioned schema and pin any SDK/CLI version before use. `ntn`/Workers execution and platform/plan limits are **unverified (2026-10-28)** on this host; run installed help instead of assuming old flags/prices.

1. Resolve the destination ID/object and retrieve its schema. A database is a container for data sources. For a row in a data source use page parent `{"type":"data_source_id","data_source_id":"..."}`; for a child page use `{"type":"page_id","page_id":"..."}`. Query the selected data source with POST `/v1/data_sources/{id}/query` and paginate cursors. Search object `id` is not interchangeable with every parent ID. [Parent contract](https://developers.notion.com/reference/parent-object) checked 2026-10-28.
2. Read page properties plus paginated block children (and property-item pagination when needed). Preserve rich text, title, relation, date/timezone and other typed values. Build the exact JSON/file payload for the authorized create/update/append; confirm property types against the destination. [Property contract](https://developers.notion.com/reference/page-property-values) checked 2026-10-28.
3. Single-part file upload: POST `/v1/file_uploads` with filename/content_type and mode appropriate to the documented size; save ID. **POST multipart** to `/v1/file_uploads/{id}/send` with authorization/version and `file=@PATH`; let curl generate the multipart boundary. GET the upload until status is uploaded, then attach via `{"type":"file_upload","file_upload":{"id":"..."}}` in the appropriate page/block field. For multi-part files follow the explicit complete-upload contract. [Upload contract](https://developers.notion.com/reference/upload-file) checked 2026-10-28; no credentialed smoke test performed.
4. Read back every write: page ID/parent/properties, appended block IDs/content and uploaded attachment status. For files, fetch the attached bytes where available and compare to the source. On ambiguous timeout search/retrieve by known ID/provenance before creating duplicates. 429 uses bounded Retry-After; access errors are not empty results.
5. Save versions, request scope and verified output IDs/URLs. A complete smoke test on a user-authorized disposable destination is create→retrieve→upload→attach→retrieve; mark any unrun stage unverified. Do not auto-publish Workers or alter account settings as a side effect of drafting.

[Capability cookbook](references/cookbook.md) retains page/database/property, Markdown, CLI and Worker/sync/webhook examples for on-demand adaptation. Its older availability/price claims are dated, unverified examples; validate before enabling those routes.
