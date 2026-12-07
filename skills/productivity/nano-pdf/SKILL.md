---
name: nano-pdf
description: Use when editing PDF page images with natural language.
version: 2.0.0
---


# nano-pdf — optional generative page editing

This tool renders pages to images, generates replacements with Gemini, OCRs them and stitches them into a PDF. It is **not a lossless PDF text-object editor**; layout, fonts, numbers, searchable text, signatures and accessibility can change. Prefer the pdf skill for structural operations. Use only when generative page editing fits the request and the user authorizes sending those pages to the configured service.

Contract inspected 2026-10-28: PyPI `nano-pdf==0.2.1` wheel SHA-256 `780338018a802edc7ef8b7438c23fef3a6fd5cc47beedf4bfba77376778db673`; `main.py` rejects page numbers below 1 and `pdf_utils.py` replaces `page_number-1`. **The CLI is 1-based**, independent of printed slide labels. The pinned release hard-codes `gemini-3-pro-image-preview`; current model/account availability and an actual edit are **unverified (2026-10-28)**. Do not substitute a guessed model or claim an edit succeeded.

1. Preflight Python 3.10+, project venv with `nano-pdf==0.2.1`, Poppler (`pdftoppm`, `pdfinfo`) and Tesseract. Run `nano-pdf --help` and `nano-pdf edit --help`; check credential presence without printing it. The package reads `GEMINI_API_KEY`; verify current provider access/billing before a paid request. [Package contract](https://pypi.org/project/nano-pdf/) documents configuration; provider requirements may change.
2. Preserve/hash the source and work on a copy. Render a contact sheet and map **1-based physical page index** to visible heading/printed label; record the exact target and instruction. If mapping is ambiguous, stop before editing. Never retry ±1 on the real document.
3. Before first use on a new runtime, use a disposable three-page fixture labeled FIRST/MIDDLE/LAST and request a unique edit on page 2. Verify only page 2 changed. This is the local activation gate; it was not run here because it requires provider access.
4. Run, using a new explicit output path: `nano-pdf edit source-copy.pdf 2 "Change only the title to Q3 Results; preserve all other content" --output revised.pdf --disable-google-search`. Search is disabled for fidelity; multiple page/prompt pairs and `--style-refs` are supported in 0.2.1 but require the same page-map checks. Keep prompts and logs.
5. Parse both PDFs, compare page count/order/dimensions and text per page, render every output page and compare to the source. Verify the intended edit semantically and visually; inspect unchanged pages for collateral changes, and all numbers/citations on edited pages. OCR text restoration is not exact text preservation. Size alone and “Done!” are not acceptance checks; individual page jobs can fail.
6. If wrong-page, missed edit, hallucination or collateral change occurs, discard the generated candidate, preserve source and report failure. Deliver only a verified candidate with explicit limitations and build/version metadata. For added slides use the package's `add --help` and explicit insertion map, then verify the new count/order.
