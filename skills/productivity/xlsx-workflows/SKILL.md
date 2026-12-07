---
name: xlsx-workflows
description: Use when creating, editing or checking Excel workbooks.
version: 2.0.0
metadata:
  aliases:
  - xlsx
  - xlsx-workbook-builder
  - xlsx-style-preserving
---


# XLSX workflows

## Shared implementation

Use the bundled `scripts/xlsx_*.py` and CSV converters for all variants. Resolve `SKILL_ROOT` to this directory, not the caller's working directory; all scripts support `--help`. Pin `openpyxl==3.1.5` in a project venv (Python 3.10+); optional LibreOffice supplies calculation, legacy .xls conversion and rendering. Record actual versions and source hashes.

1. Inventory sheets, dimensions, merges, formulas, cached values, styles, hyperlinks, row/column dimensions, tables, validation, protection and defined names with `scripts/xlsx_read.py input.xlsx --sheets` plus the relevant dump options. Preserve the original and edit a new output path or copy. Load editable workbooks with `data_only=False`; saving a `data_only=True` load discards formulas.
2. Build from JSON with `scripts/xlsx_create.py spec.json out.xlsx`; schema and supported fields are in its docstring/help. Supports rows, sparse cells, dates, number formats, charts, tables, merged cells, filters, freeze panes, validation, names, protection, notes and links. Use actual values/units and keep unknowns as text or blanks, never inferred numbers.
3. For edits use `xlsx_edit.py` with `--out`, or copy first. For structural changes use `xlsx_restructure.py`; inspect its `not_shifted` output and [reference limits](references/restructuring.md). No helper guarantees arbitrary Excel feature preservation: chart anchors, images, external links, unsupported extension XML, macro components and formula edge cases need separate comparison. For macro-enabled files, use a tested `keep_vba=True` path; these `.xlsx` CLIs do not certify macro fidelity.
4. Write formulas explicitly and request recalculation. openpyxl does not evaluate formulas. `xlsx_recalc.py` uses LibreOffice; `recalculated:false` is incomplete even if exit code is zero. Read formula strings and recomputed cached values separately. Inspect calculation errors and expected totals.
5. Reopen output and compare with the input/spec: sheet order, row IDs/counts, typed values, formulas, names, merges, dimensions and hyperlinks. For edited templates compare untouched cells and required OOXML parts too. Render representative sheets with LibreOffice; inspect all printed pages when delivering a PDF. Record any unverified feature/layout instead of claiming fidelity.
6. Deliver the verified output and saved input/generator/lock metadata using the available attachment mechanism. Public upload is only a configured, authorized delivery route.

## Variants and triggers

### xlsx — create, inspect, edit, convert and recalculate

Use [command reference](references/commands.md). CSV import/export accepts explicit encoding/delimiter; type inference may not understand decimal commas or IDs with leading zeros. CSV carries one sheet and no styling/formulas as executable workbook objects. Convert legacy `.xls` with LibreOffice before processing. Sheet names are limited to 31 characters and exclude `[]:*?/\`. Sheet protection discourages edits; it is not encryption.

### xlsx-workbook-builder — large JSON/JSONL multi-sheet reports

Keep data in UTF-8 source files and generate the workbook with a saved script. Start from [build skeleton](templates/build_xlsx_skeleton.py); choose Chinese/English labels, per-sheet widths, wraps and explicit row heights for long merged notes. Verify syntax after substantial edits; tool-specific payload limits are not universal. Quote alphanumeric IDs. Compare each source record ID, count and populated URL to the output, not just file size. Read [builder pitfalls](references/pitfalls.md) when extending the skeleton.

### xlsx-style-preserving — existing BOM/template, 排版统一

Probe the existing per-sheet palette and data/URL/footer rows before editing. Use `scripts/style_copy.py` for cell styles (including protection) and row dimensions; copy hyperlinks only when the new row should retain the same destination. The helper does not insert rows, translate formulas, copy merged ranges, charts or conditional formatting. Define which properties must survive and verify them after save.

Insert above footers with the restructuring helper and explicitly decide whether existing totals should expand or remain a historical subtotal. Recheck shifted merges and formulas. Preserve theme colors by copying fonts; when inspecting, branch on `color.type` rather than assuming `.rgb`. Set actual `cell.hyperlink` objects; use public `iter_rows()` to count them. Keep numeric prices numeric and “TBD/verify” as text. Compare untouched cell values/formulas/links/styles and dimensions; inspect the visible result for clipping.
