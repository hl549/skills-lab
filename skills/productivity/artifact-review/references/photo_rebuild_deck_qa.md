# Photo-rebuild deck QA — session patterns (2026-10, 21-slide talk rebuild)

Extends SKILL.md for decks rebuilt from photographs of projected slides
(see the `presentation-workflows` skill for the build workflow).

## vision_analyze premise mismatch (recurring in multi-slide QA)

When batching vision QA across many render PNGs, the model's report can
describe a DIFFERENT slide than your question names — either you passed
the wrong index or the question's page label doesn't match the image.
The model usually flags it itself ("this image is not …"). Rule: if the
reported content doesn't match the question's premise, re-verify which
file was passed before acting on the report. Do not "fix" a slide based
on a mismatched report — that edits the wrong slide.

## Chart annotation callouts bury the curve (generation-time fix)

Label boxes placed at data-point positions inside a plot area cascade over
each other and hide the curve tail and axis ticks (seen with 5–6
"innovation" markers on line charts). Vision flags it as "annotation boxes
overlap each other and cover the plot". Fix at generation time: shrink the
chart height and list the annotations as a numbered list BELOW the chart,
each item short enough to fit one line.

## Schematic data disclosure

If source data are illegible, preserve visible anchors and mark the other cells/values unknown. Do not fabricate sampled/seeded values as reconstructed evidence. A separately requested explanatory schematic must be visibly labeled ON the slide, distinguish measured anchors, and carry the same disclosure in notes/delivery.

## Per-slide QA batching

Batch 4 vision_analyze calls per turn on the highest-risk slides (long
text lists, tables, charts, dense multi-panel layouts) and still inspect every slide at a legible resolution. Render at 80 dpi is enough for layout QA;
bump to 150 only for glyph/overflow disputes on specific slides.
