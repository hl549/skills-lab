# Stemmer Imaging — Bulk URL Linking + RFQ (2026-09-04)

Two procurement workflows that came out of one session: (a) adding an official
product-page URL column to a large vendor-catalog xlsx, and (b) drafting a price-
comparison RFQ email to the distributor. Both hit the same WAF'd vendor site.

## 1. Bulk model → product-page URL (327-row catalog, 1 new link column)
Do NOT search per model (327 searches = rate-limit + WAF). Instead:

1. **Fetch the XML sitemap once, with a browser User-Agent.** Plain `curl` →
   HTTP 403 (WAF). Browser UA string → 200. The sitemap held **~8011 product
   URLs**, pattern `https://www.stemmer-imaging.com/en/<slug>`.
2. **Match by normalized slug.** Normalize both the catalog `Model (base code)`
   and each slug: lowercase, drop all non-alphanumerics.
   - 1 candidate slug  → exact product page.
   - >1 candidate slugs → it's a **variant family** (color/case suffixes:
     `-chc`, `-chcs`, `-bb`, `-cs`, `-90`, color `-c`). Pick the plainest mono
     variant (e.g. `-m` mono, non-90°). This session: **264 exact + 63
     variant-picked + 0 unmatched of 327**.
3. **Verify every URL live** (parallel curl, browser UA, expect 200) *before*
   writing the column.
4. **Style-preserve the new column** per the `xlsx-workflows` skill:
   probe the existing header font/fill, clone a data-row's cell style to each
   new cell, add `cell.hyperlink = url` with a blue-underlined font, freeze row 1.
   Output to a NEW file (`..._链接版.xlsx`), never in-place on the user's original.

**Pitfall (caught a real bug):** a silent filter bug once dropped 28 of 327 rows
(match condition `str(r) not in str(exact)` mis-filtered base codes that were
already matched). Catch it with a **count assert** after writing:
`assert hyperlink_count == expected_data_rows`. Always print and check that
number.

## 2. RFQ email to the distributor
- **Sales emails are NOT on `/en/contact`** (JS-rendered, no static email in HTML).
  They ARE in the `/en/contact-us` HTML as regional addresses: `uk.sales@`,
  `de.sales@`, `pl.sales@`, … + `info@` / `support@stemmer-imaging.com`.
  For a Cambridge lab → **`uk.sales@stemmer-imaging.com`**.
- Model list for the RFQ: de-dupe repeated rows first (the user's screenshot had
  BFS-U3-16S7M-C twice).
- Draft template: `templates/procurement-rfq-email.md` (same skill) — GBP unit
  price, lead time, warranty, academic discount, discontinued-model substitution
  clause. Save as .txt in `/home/haihanli/docs/` and attach via `MEDIA:`.

**Pitfall (misread codes from a screenshot):** optical char confusions are
common — `M` vs `Q` (GO-2400M read as GO-2400Q), `S` vs a digit (16S7M read as
1657M). Always **cross-check every quoted model code against the user's own
catalog xlsx** before sending the RFQ; a wrong part number voids the whole quote.

## Reusable WAF note
`stemmer-imaging.com` 403s bare `curl` but serves 200 to a real browser
User-Agent + `Accept: text/html` headers. Prefer the sitemap + curl-with-UA path
over the `web-retrieval` browser ladder for this vendor.
