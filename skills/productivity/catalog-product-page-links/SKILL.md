---
name: catalog-product-page-links
description: Use when adding exact product-page links to a catalog.
version: 2.0.0
---


# Catalog product-page links

Preflight Python 3.10+, `openpyxl==3.1.5` in a project venv, HTTP/browser access and a copy of the input workbook. Record input hash and exact row IDs/model/spec/variant constraints. Resolve links; never purchase or silently substitute a model.

1. Enumerate the vendor's sitemap/index or structured catalog using bounded GETs and proper XML parsing. Retain original URLs and raw model strings; lowercase/alphanumeric normalization is a candidate-search aid only and can collapse distinct SKUs.
2. Match candidate pages by exact manufacturer/model/part number **and required attributes** (sensor/color, mount angle, housing, interface, region/pack). A unique slug is not enough. Strip vendor prefixes only after preserving identity; shortest/mono/non-90 preferences never prove the requested variant.
3. GET each candidate and validate HTTP/content, displayed SKU/title and relevant specifications. Record page evidence and timestamp. A 200 response proves reachability only; interstitials, redirects to category pages and missing identity are unresolved. Respect rate limits and available access; a 403 is not a site-down conclusion.
4. For ambiguous base codes retain candidate URLs with differences and a `match_status=ambiguous`; leave the canonical link unresolved until evidence/request resolves it. A miss remains `not-found`; never synthesize a plausible slug. Do not force every row to have a verified link.
5. Write a new workbook with actual `cell.hyperlink` targets, a status/evidence column and per-sheet matching styles using xlsx-workflows. Preserve original columns/formulas/styles/dimensions. Count verified links against verified matches, not total rows; report unresolved totals.
6. Reopen and compare **every** row ID, chosen URL/value/hyperlink target and match status to the resolution manifest. Compare untouched cells/formulas/styles and inspect representative rendered sheets for clipping. Deliver the enriched copy plus ambiguity list and provenance.
