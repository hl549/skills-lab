---
name: paper-close-reading
description: Use when closely analyzing one research paper.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms:
- linux
metadata:
  hermes:
    tags:
    - papers
    - pdf
    - literature-review
    - digest
    - research
    related_skills:
    - ocr-and-documents
    - literature-review-pipeline
---


## Preflight and acceptance

Record exact paper version/DOI, pages and reading coverage. Build a claim ledger with source passage/page/figure/table, units, assumptions and whether a statement is an author claim, your inference or established evidence. Verify every quantitative claim and equation against the paper; distinguish reported correlation/causation and limitations. Re-read the final note against this ledger, citations and the user’s research question, not merely file/link/language checks. Mark inaccessible or unread sections and avoid extrapolating beyond the evidence.

Unless a dated check is stated, service/CLI examples below are **unverified (2026-10-28)** on this host. Discover the installed help/schema, pin the validated release/environment, and record skipped checks instead of reporting success.

# Paper Close-Reading Digest

Structured deep read of ONE specific paper (the user drops a PDF, DOI, or arXiv link and wants to *understand* it). Distinct from search tasks: `literature-review-pipeline` and `literature-review-pipeline` discover papers; this skill digests one.

## User preferences (binding)
- Deep structured synthesis: tables + formulas + methods. Never a list of titles or a shallow plot summary.
- Long inline analysis gets truncated by WeChat: full report goes to a `.md` file sent as WeChat attachment; chat gets only a 2–4 bullet summary + the link.
- If the document is for the user's UK advisor or any English-speaking reader: write the WHOLE digest in English (no CJK in headings, tables, or notes).

## Steps
1. **Locate the file.** Discover the actual attachment path from the current tool response; no Hermes cache path is assumed. `ls -la` + `file` for page count. Name your output file with the real paper name: `~/docs/FirstAuthor_Year_精读.md` (or `_EN.md`).
2. **Extract text.** For text-based PDFs the zero-install path is system `pdftotext -layout in.pdf out.txt` (poppler-utils, usually preinstalled; use it when no venv has pymupdf — the ocr-and-documents helper hard-depends on it). Confirm quality: `wc -l` + `head`. Near-empty output → scanned PDF; use pdftoppm + vision or marker OCR.
3. **Scan structure before reading content.** Regex section headings (`^\s*\d+\.\s+[A-Z]`, References, Conclusions), print section starts with line numbers, then read targeted line ranges only (governing equations → analytical results → applications → conclusions). Don't dump 1000+ lines into context at once.
4. **Write the digest** with the fixed skeleton in `templates/paper_digest_structure.md` (copy, don't invent structure ad hoc). Every section earns its place; delete any section with nothing substantive.
5. **The "relevance to user's research" section is the most valuable section.** 2–4 bullets, each specific and actionable: which measured quantity from the user's experiment maps onto the paper's observable, which criterion can be validated, where the user's setup differs from the paper's assumptions, how to position it in an introduction relative to the user's existing method references. Vague "this is related to your work" bullets fail the gate.
6. **Deliver:** Save to the requested workspace path, reopen the note and verify source-backed claims. For requested WeChat delivery use wechat-delivery with an authorized destination and byte/read-receipt checks; do not assume a public host.

## Pitfalls
- `pdftotext -layout` mangles two-column equation alignment (JFM/Elsevier: equation numbers drift right). Quote equation numbers (2.3, 3.1a…), don't try to reproduce fully aligned multi-line math in markdown.
- Journal running headers and repeated DOI footnotes ("https://doi.org/... Published online by...") pollute extraction — filter them when assembling tables.
- Don't inline the full paper into the chat message; WeChat truncates. Attachment + short summary only.
- Dimensionless groups / regime criteria: always pair the symbol table (symbol | definition | physical meaning) with the critical-value or regime table — numbers without the table get misread.
- Cite the full reference (authors, journal, vol, pages, doi) at the end; list key internal references the user may need (the paper's own citation chain often IS the literature-review narrative).

## Verification
- Digest file exists with sane line count (`wc -l`).
- Catbox link returns HTTP 200 (`curl -sI`).
- If English-only was required: `grep -P '[\x{4e00}-\x{9fff}]' file.md` returns nothing.
