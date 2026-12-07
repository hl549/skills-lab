---
name: presentation-workflows
description: Use when building, editing or reconstructing slide decks.
version: 2.0.0
metadata:
  aliases:
  - powerpoint
  - explainer-slide-decks
  - slide-deck-reconstruction
---


# Presentation workflows

## Shared PPTX core

1. Preflight Python 3.10+ and pin `python-pptx==1.0.2` in a project venv. Probe fonts, LibreOffice and Poppler (`pdftoppm`/`pdftocairo`) for render/export. Record source assets/spec hashes and tool versions. The bundled Python helper CLI is the local contract; run `--help` from this skill root.
2. Preserve original decks/photos and use an output copy. `scripts/pptx_create.py spec.json out.pptx` builds structured JSON; `pptx_from_template.py` fills branded templates; `pptx_edit.py --output out.pptx` edits; `pptx_read.py --outline` inventories content. See [PPTX mechanics](references/pptx-mechanics.md) for full schema, chart ops, notes and relationships. Legacy `.ppt` needs conversion first.
3. Build editable text, shapes, tables and native charts when source data supports them. For custom layouts save a Python generator with shared primitives/palette at the top and a clear block per slide. A flattened screenshot can be a reference, but does not satisfy an editable reconstruction. Keep commentary in notes; preserve source wording, units and uncertainty.
4. Read back every slide's texts, tables, notes, chart values, images and ordering. XML manipulation and chart replacement have limits: no generic cross-deck cloning; duplicated chart slides are refused; mixed-run replacement can lose formatting; footer placeholders depend on the template. Inspect these changes explicitly.
5. Run `scripts/pptx_render.py out.pptx --outdir render`. Its `rendered:false` JSON is **incomplete**, even with exit 0. Inspect **every slide** for clipping, density, glyph substitution, arrowheads, intended highlights, source fidelity and label/data correctness. Source XML alone cannot prove visible glyph correctness. After a local fix recheck affected slides; after global font/theme changes recheck all slides. Save preview/render manifest and final hashes.
6. Deliver editable PPTX and requested PDF preview with generator/data. Rendering differences across PowerPoint/LibreOffice remain a limitation; missing rendering tools must be disclosed. Publishing, committing and delegation follow the user's scope, never a mandatory build step.

## Variants and triggers

### powerpoint — create, inspect, edit or branded template

Use the bundled shared helpers for JSON decks, text/notes/image extraction, chart refresh, image swap, reordering, backgrounds, footers, hyperlinks and template values. Use direct python-pptx for dense custom diagrams. Chart data round-trips only supported category/series values; compare preserved data before delivery.

### explainer-slide-decks — educational deck / lab talk / 养眼

Use [lab-talk narrative/preferences](references/lab-talk-design.md) and [palette](references/palette-and-deck-structure.md). Prefer one concept per slide and readable whitespace; expand a crowded deck within the brief. Use soft fills with sufficient contrast, clear lines, a mini system map for component context, and speaker notes for detail. A one-term deep dive gets a definition, analogy, short functions and takeaway. Preserve the usefulness/verification framing for AI-in-research talks without treating it as a universal claim about all AI use.

### slide-deck-reconstruction — photographs of projected slides

Inventory only supplied/identified photos, deduplicate angles and map photo IDs to printed page numbers. Transcribe verbatim separately from interpretation; crop dense regions and mark `[illegible]`/`[obscured]`. Use narrative order only when numbering is absent and disclose ambiguity. Never invent missing pages or unreadable numerical cells: leave visible blanks/unknown markers. An optional qualitative schematic must be separate, visibly labeled **schematic — not recovered data on the slide**, and must not mix generated values into recovered measurements. Preserve legible numbers exactly and document their source photo/crop. Requested current commentary goes in dated, cited speaker notes. See [fidelity checks](references/second_pass_fidelity.md); its source-specific typography advice is optional.
