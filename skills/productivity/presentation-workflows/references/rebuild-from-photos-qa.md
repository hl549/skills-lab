# Rebuild-a-talk-from-photo-slides + visual QA protocol (added 2026-10-26, AI Research Inspiration Day session)

Class: user photos an existing talk; goal is a new editable deck that
transcribes legible text verbatim, keeps original English wording, and
adds Chinese speaker notes per slide. Proven at 22→43 page scale.

## Workflow
1. Cache incoming photos; dedupe against earlier batches before building.
2. Write new slides as separate fragment files (`ins_*.py`), then assemble
   into `build_deck.py` at a narratively-correct insertion point (find the
   `new_slide(` boundary with grep, insert before it). Keeps the build
   script reviewable and the assembly one-shot.
3. Unphotographed / obscured pages: do NOT invent content. Schematic
   values on charts are explicitly labeled; marker counts must match the
   photo exactly (no invented gradient dots).
4. Build + render: `.venv python build_deck.py && soffice --headless
   --convert-to pdf && pdftoppm -png -r 80`. Verify page order with
   `pptx_read.py --outline` or a per-slide first-text dump BEFORE visual QA.

## Visual QA protocol (the part that catches real defects)
- Batch `vision_analyze` ~5–6 of the MOST COMPLEX new pages in parallel,
  each call with a specific 2–4 point checklist (overflow / overlap /
  truncation / count). Skip QA on simple text pages.
- Defect classes seen and their fixes:
  - **Decorative chips/labels overlapping body text** (side-column
    numbered lists are the usual collision zone) → move chips to free
    space below the blocks they annotate.
  - **Text wrapping inside a small oval hub** ("Teamwork" → "Teamwor/k")
    → grow the shape AND bump the font; re-anchor attached chips and
    connector-line endpoints.
  - **Arc/arrow shapes landing inside the box they should bridge** →
    reposition into the open gutter between rows; direction must match
    the caption's described flow.
  - **Chart marker count ≠ photo** → keep only markers actually visible
    in the source.
- After patching: full rebuild + re-render, then re-vision ONLY the
  touched pages.

## Vision-as-QA caveats
- The vision fallback model mis-reads fine print: it reported "Courtauld"
  where the deck correctly said "Courtade". Before "fixing" anything
  vision reported, re-verify by cropping the exact region
  (`vision_analyze` with `region=[x1,y1,x2,y2]`) or by reading the
  build-script string. Vision reports are defect CANDIDATES, not ground
  truth.
- Overlap/position reports are reliable; character-level reading is
  weaker — trust structure, re-check letters.
