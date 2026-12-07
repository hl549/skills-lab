# Codex deck-build QA — session patterns (agent-intro deck, 2026-10)

Durable learnings from building + auditing an 8-slide English deck via Codex
(gpt-6-astra, xhigh) for a fluid-mechanics group talk. These extend SKILL.md.

## User-specific example copy MUST be fact-checked, not recalled
The deck's examples referenced the user's real work. Recalled details were wrong:
- Claimed "OpenFOAM" → the user's plume runs are actually a **custom MATLAB
  engine** (`engine/+plume/`, CN liquid step + bubble parcel + pressure
  projection; `matrix_pool.m` + `run_20x_case.m`), NOT OpenFOAM.
- Claimed "28 cases" → real layout is a **20× matrix (20 cases)** + **8 W1
  parameter-variation cases** (28 total tars).
- Fix: before writing any user-specific number/name/quantity into a brief,
  verify against the actual repo — here `plume20x-data/README.md`,
  `data/DATA_README.md`, and `specs_20x/*.json`. Session history (session_search)
  is a POINTER to where to look, not a source of truth. The user catching the
  error ("你确定是openfoam？") is the signal to re-verify.

## Preview font can be WRONG while the file is CORRECT
- LibreOffice renders Calibri → Carlito. Carlito **lacks ≠ and renders it as
  '/'**. The PPTX text was correct (`Fluent ≠ correct`); only the preview lied.
- Defense 1: avoid rare glyphs in copy (rewrote to "Fluent output is not proof
  of correctness").
- Defense 2: confirm real content by **extracting text with python-pptx**
  (iterate `slide.shapes` → `text_frame.paragraphs`), not by trusting the PNG.
- So "no overflow / no tofu" checks on the preview are necessary but not
  sufficient for text CORRECTNESS — pair with a text extraction.

## Two proven brief variants
- **Build brief**: exact copy per page ("use ONLY this copy, no new claims"),
  low-contrast palette, fonts, render commands, commit, and a final-answer
  checklist that includes "confirm no footnote lines" for minimalist decks.
- **Audit/fix brief** (user: "check the logic and errors"): dump every slide's
  current text verbatim into the brief, state the intended narrative the deck
  must stay consistent with, list numbered known-issues to verify+decide, and
  require the agent to (a) list every issue with **before → after** wording,
  (b) fix the script, (c) re-render, (d) commit. This produced a concrete,
  reviewable diff (e.g. "→" misuse in titles, "The LLM's limit"→"The LLM
  alone", "The tool"→"The components" for non-tools, S2-vs-S6 loop
  attribution, S5/S6 overlap, S8 center-box grammar).
- **Self-checking build script**: have the agent add a `validate(prs)` that
  asserts invariants (font per run, min font size, no pure `#000000`/`#FFFFFF`,
  no "footnote"/"bottom note" shapes, expected mini-map tile counts, every shape
  inside canvas). Every regen then fails loudly on regression instead of
  drifting. The deck's script gained this across iterations and it held.

## Style preferences this user holds for group-talk decks
- Low-contrast, soft palette (no pure black/white, no saturated primaries).
- Minimal copy per slide; **no small footnote / bottom-note lines** (they were
  removed on request and kept removed).
- Per-slide "where it fits" footer: a mini whole-agent map with the current
  module highlighted, others greyed; full map on the last slide.
