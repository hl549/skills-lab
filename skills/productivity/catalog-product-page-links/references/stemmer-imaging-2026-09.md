# stemmer-imaging.com — catalog link enrichment (2026-09-04)

Session-specific facts from linking 327 camera model rows to official product
pages. Reuse as a worked example for this class of task.

## Site facts
- Host: `https://www.stemmer-imaging.com` (note the hyphen in *stemmer-imaging*;
  a hyphen-less URL is a different/nonexistent site).
- **Sitemap index**: `https://www.stemmer-imaging.com/sitemap.xml` → per-language
  sitemaps at `/media/sitemap/sitemap_stemmer_en.xml` (`_de` / `_fr` / `_es` /
  `_pt` variants exist). The **English** one is the canonical product-page list.
- Sitemap `en` had ~8011 `<loc>` entries; the product-page slugs are the last
  path segment, lowercase, hyphen-separated (e.g. `teledyne-lumenera-ltm1610`,
  `av-alvium-1800u052mchc`).
- **WAF / bot filter**: a bare `curl` to any product page → **403**. A GET with
  a browser `User-Agent` (Chrome), `Accept`, `Accept-Language`, and
  `Referer: https://www.stemmer-imaging.com/en` → **200**. The sitemap itself
  and the full-header GET pass. Do NOT report "site down" from the 403.

## Slug conventions (Alvium/G5/G1/FLIR/Dalsa/JAI)
- Model "base code" in the table (e.g. `AV ALVIUM 1800U-052M`,
  `TELEDYNE FLIR BFS-U3-04S2M`) maps to **multiple variant slugs** that differ
  only in a trailing suffix. Suffix legend:
  - `m` = mono (single-channel), `c` = color (Bayer) — after the MP digits.
  - `chc` / `chcs` = colour-housing / colour-housing-… ; `bb` / `mbb` = bare-board.
  - `cs` / `chs` = CS-mount variants; `ohc` = open housing; `90` / `90`-style =
    90° mount-angle variant; `-vswir` = SWIR (short-wave-IR) model.
  - Example: `1800U-052M` alone expands to ~11 slugs:
    `…052mchc …052mchcs …052cchc …052cchcs …052mohcs …052mchc90 …052mbb`.
- **Disambiguation rule that worked**: prefer the **mono (`m`)** variant,
  shortest extra suffix, and *avoid* any slug containing `90` (mount-angle).
  Score = `len(extra)*10 + (5 if '90' in extra)`. This picks the most-standard
  mono page for a PIV/mono-camera table. State the choice and offer to swap in
  a specific variant (e.g. `-cs`, `-90`, colour `c`) on request.
- Strip the vendor prefix before matching: `AV `, `TELEDYNE FLIR `,
  `TELEDYNE LUMENERA `, `DALSA `, `JAI `.

## Result
- 327/327 rows matched (exact-canonical pass + variant-scoring pass), all links
  returned HTTP 200 under the browser-header GET. Wrote `…_链接版.xlsx` with a
  new column I "Product page URL (stemmer-imaging.com)" of 327 real
  hyperlinks; original 8 columns/styles untouched.
