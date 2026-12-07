---
name: cjk-pdf-reports
description: Use when creating Chinese or bilingual PDF reports.
version: 2.0.0
metadata:
  aliases:
  - cjk-pdf-report
  - cjk-pdf-reports
---


# CJK PDF reports

## Shared build and verification core

1. Preserve the supplied data, citations, language and source files. Record output paths, fonts, data hashes and package/native-library versions in a build manifest. Build in a project-local environment; do not commit or publish unless requested.
2. Preflight Python 3.10+, `weasyprint --info`, `fc-match ':lang=zh'`, `pdfinfo`, `pdftoppm` and `pdftotext`. Pin `weasyprint==70.0` in a venv and freeze resolved dependencies after a successful build. Pango/FreeType/fontconfig are native dependencies; pip alone cannot install a missing system Pango. Follow the platform-specific [installation contract](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html) (checked 2026-10-28). This export has not run a CJK render on this host: runtime unverified (2026-10-28).
3. Inspect actual font files/coverage. For a TTC, `fontTools.ttLib.TTCollection(path).fonts` exposes its faces: CFF outlines cannot be fed to ReportLab's TrueType embedding path. This is a font/backend compatibility constraint, not a ban on ReportLab for all CJK fonts. WeasyPrint through Pango is the preferred path here.
4. Save the HTML/CSS, local images and a `report_build.py` that calls `HTML(filename=str(html_path), base_url=str(project_dir)).write_pdf(str(output))`. Use `<html lang="zh">` (or selected language), an installed CJK family with Latin/math fallbacks, explicit page size/margins and local assets. Font fallback must also cover minus signs and mathematical symbols. For matplotlib figures use the scientific-figures workflow.
5. Tables: fixed layout, explicit column widths, `border-collapse: collapse`, `th,td {box-sizing:border-box; overflow-wrap:anywhere;}`; avoid splitting short rows. Read [table overflow](references/weasyprint-table-overflow.md) for dense landscape reports. Oversized rows still need redesign.
6. Read back `pdfinfo` and extracted text; compare page count, required text, figures, units and citations to inputs. Render **every page** with `pdftoppm -png -r 150 report.pdf render/page` into an existing output directory. Inspect glyphs, table margins, clipped URLs, math and figures at readable resolution. Record page-by-page pass/fail/incomplete; unavailable visual inspection is incomplete, never clean.
7. Rebuild from the saved inputs and locked environment. Compare content, page count and rendered layout. PDF metadata, fonts and native render versions can change bytes; byte identity is only a separate target if timestamps/metadata and the complete toolchain are controlled. Hash final delivered files to identify them, not to prove correctness.

## Variants and triggers

- **cjk-pdf-report** — “中文 PDF”, “Chinese PDF report”, “图文报告”: use the shared core and [Chinese build brief](templates/codex_report_brief.md).
- **cjk-pdf-reports** — bilingual technical reports with tables, figures and math: use the same core, retaining selectable report language and symbol/font fallback checks.
- **Delegated authoring** — only when requested/available: pass all real data and the exact build environment in the brief; independently rebuild, read back and inspect the result. The external-coding-agents skill supplies vendor launch mechanics; an agent's completion statement is not verification.
