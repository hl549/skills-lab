# WeasyPrint Table Overflow — box-sizing & pixel QA (validated 2026-10-28)

## The overflow
A 6-column landscape table with `table { width:100%; table-layout:fixed; }`
AND explicit per-column % widths STILL ran 70px past the content box —
exactly the 12mm right margin. The blue header background ran to the
physical page edge; long github URLs in the last column were clipped
mid-string.

**Root cause:** th/td default to `box-sizing: content-box`. Under
`table-layout: fixed`, each column's declared width sizes the CONTENT
box; the cell's padding (e.g. 4.5pt left+right) + borders are added on
top. With 6 columns that cumulative overage exceeded the content box.

**Fix (both required):**
```css
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
th, td { box-sizing: border-box; }
```
With `border-box`, declared column % includes padding+border → table
fits the content box exactly. Verified: header right edge 1669px vs
content-box limit 1683px @150dpi A4 landscape.

## Why visual QA missed it
- 80dpi downscaled render + vision_analyze reported the table as
  "aligned with the margin line" — false. Vision transcription of dense
  table layouts is unreliable for sub-margin judgments.
- `pdftotext` doesn't expose layout at all (text layer looked fine).
- **Pixel check that caught it** (150dpi):
  1. `pdftoppm -png -r 150 report.pdf /tmp/pg`
  2. For each page, find the rightmost pixel with dark/non-white color
     in the header/row bands (scan columns from the right, tolerance
     ~24 for anti-aliasing).
  3. Compare to content-box edge = page_px − margin_px
     (A4 landscape @150dpi: 1754 − 70 = 1684).
  4. Any content pixel beyond the edge = overflow.
  5. Probe shortcut: crop the last ~100px strip, upscale 10x
     horizontally, and look for table background color (navy header)
     running to the image edge with NO white margin gap.
- Also cross-check with a minimal repro: a standalone HTML with the
  same column widths + a `body{margin}` vs `body{margin:0}` pair proves
  whether the table (not the page) is the overwider.

## Related
- Row page-breaks: `tr { page-break-inside: avoid; }` keeps a row's
  cells on one page (name on page N, rest on N+1 is a separate bug
  class — visually reads as "missing cells").
- report_qa.py (report-review skill) now automates the 150dpi
  overflow check in its `cjk` step.
