# WeasyPrint Table Overflow — box-sizing & 150dpi pixel QA (validated 2026-10-28)

## The overflow
A 6-column landscape table with `table { width:100%; table-layout:fixed; }`
AND explicit per-column % widths STILL ran 70px past the content box —
exactly the 12mm right margin. The blue header background ran to the
physical page edge; long github URLs in the last column were clipped
mid-string ("github.com/lean-" cut off).

**Root cause:** th/td default to `box-sizing: content-box`. Under
`table-layout: fixed`, each column's declared width sizes the CONTENT
box; per-cell padding (e.g. 4.5pt left+right) + borders are added ON
TOP. 6 columns of overage exceeded the content box.

**Fix (both required):**
```css
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
th, td { box-sizing: border-box; }
```
With `border-box`, column % includes padding+border → table fits the
content box. Verified post-fix: header right edge 1669px vs content-box
limit 1683px @150dpi A4 landscape.

## Why visual QA missed it
- 80dpi downscaled render + vision_analyze reported the table as "aligned
  with the margin line" — false. Vision transcription of dense table
  layouts is unreliable for sub-margin judgments.
- `pdftotext` exposes no layout (text layer looked fine).
- **Pixel check that caught it** (150dpi):
  1. `pdftoppm -png -r 150 report.pdf /tmp/pg`
  2. Per page, find the rightmost dark/non-white pixel in header/row
     bands (scan columns from the right, tolerance ~24 for AA).
  3. Compare to content-box edge = page_px − margin_px
     (A4 landscape @150dpi: 1754 − 70 = 1684).
  4. Any content pixel past the edge = overflow.
  5. Probe shortcut: crop the last ~100px strip, upscale 10x
     horizontally, look for table background (navy header) running to
     the image edge with NO white margin gap.
- Minimal-repro cross-check: standalone HTML with the same column
  widths, one copy `body{margin:0}` one `body{margin:12mm}` — if the
  table is the overwider, it exceeds both identically.

## Related
- Row page-breaks: `tr { page-break-inside: avoid; }` keeps a row's
  cells on one page (name on page N, rest on N+1 reads as "missing
  cells" — a separate bug class).
- `report_qa.py` (report-review skill) now automates this 150dpi
  overflow check in its `cjk` step.