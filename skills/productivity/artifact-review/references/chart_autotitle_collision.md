# Chart auto-title collision (python-pptx) — generation-time fix

From the 2026-10 photo-rebuild deck QA (see `presentation-workflows`).

A big series-name word ("RMSE", "Score") appears at the top/center of a
plot area, overlapping the legend or an overlay title row: this is
python-pptx's DEFAULT CHART TITLE (shows the first series name), not a
stray textbox.

- QA signature: vision report says "large bold 'RMSE' label misplaced /
  covers the legend line" or "series name colliding with the title".
- Fix in the build script: `ch.has_title = False` right after
  `add_chart` (wrap in try/except for older python-pptx versions).
- Same collision family: an overlay title box and a right-aligned
  subtitle box placed on the same row overlap at 16:9 — stack them
  vertically instead.

Related second-pass lesson (user resends the same photos with richer
descriptions): re-diff the built deck before declaring it final —
targeted disambiguation queries ("is the letter J or L?") instead of
generic re-transcription; re-QA only the changed slides.
