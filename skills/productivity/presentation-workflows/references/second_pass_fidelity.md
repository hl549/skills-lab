# Second-pass fidelity re-check + chart-title collision

Session notes from the 2026-10 AI Research Inspiration Day rebuild
(21 → 22 slides). Two lessons that surfaced on the SECOND delivery pass,
after the user re-sent the same photo set with richer in-context
descriptions.

## 1. Chart auto-title collision (python-pptx)

`shapes.add_chart()` gives every chart a DEFAULT TITLE showing the first
series name. For a chart built with `add_series("RMSE", vals)` this
renders as a big bold "RMSE" at the top-center of the plot area — a
separate text object that collides with any overlay title/legend boxes
you place there and buries the legend row.

- QA signature (what vision reports): "large bold 'RMSE' label misplaced,
  covering the legend line" or "series name overlapping the title".
- Fix at generation time: set `ch.has_title = False` immediately after
  `add_chart`, wrapped in try/except for older python-pptx versions.
- Same collision family: do not put two overlay boxes on one row — a
  bold title box and a right-aligned grey subtitle box will overlap at
  16:9. Stack them vertically (title row, subtitle row below it).

## 2. Second-pass fidelity re-check (user resends the photos)

When the user re-sends the same photographed slides — often with a
richer machine-generated description of each frame attached — DO NOT
declare the already-built deck final. Diff it against the fresh reading.
A second pass routinely catches things the first pass missed:

- Missed STRUCTURAL elements: an outline/TOC page, an embedded paper
  thumbnail on the discussion slide. (Adding these moved the deck from
  21 to 22 slides.)
- One-character / word fixes: a function signature read as
  `L_asymptotic` is actually `J_asymptotic`; a closing quote read as
  "to try and assess" is actually "to verify and assess"; a column date
  05-10 is actually 05-24.
- Label/caption wording corrections.

Technique: use TARGETED disambiguation queries, not a generic
re-transcription. Ask the specific thing — "Is the first letter of the
Python function signature J or L? Quote it verbatim." / "Quote the
closing quote's 'verify' vs 'try' wording." Single-character or
single-phrase questions get reliable answers; a generic "re-transcribe
this slide" just re-reports the first pass's error.

The build script is the patchable artifact: apply small `patch` edits,
rebuild, re-render, and re-QA ONLY the changed slides (render index →
vision_analyze). This made the 21→22 revision cheap and kept the
unchanged 20 pages from re-QA churn.

## What NOT to do

- Do not silently fill in occluded/ambiguous text on the second pass
  either — mark guesses with brackets and flag them in the delivery
  message, as on the first pass.
- Do not re-run full-deck QA after a two-slide change; re-verify only
  the slides you touched.
