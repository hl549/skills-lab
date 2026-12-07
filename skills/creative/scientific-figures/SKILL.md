---
name: scientific-figures
description: Use when creating or checking scientific figures.
version: 2.0.0
metadata:
  aliases:
  - matplotlib-figures
  - matplotlib-plot-qa
---


# Scientific figures

## Shared figure and QA core

Preflight Python 3.10+ with `matplotlib==3.10.7`, inspect actual NumPy/font versions, and use a project venv. Resolve helpers/templates from this directory. Probe installed CJK and math fonts; prefer an available CJK family followed by DejaVu Sans for mixed labels. Preserve raw data/spec, units, seeds and generator beside outputs. No fixed interpreter or image-capability assumption applies across hosts.

1. Start with [figure scaffold](templates/figure_scaffold.py), configure real output paths/fonts and chosen language. For schematics use explicit limits and one connected polyline per pipe so elbows join. Keep patch imports at module scope. Export PNG at an appropriate DPI and SVG for vector use; inspect both file types and expected dimensions.
2. Audit **all figures and axes**, including twin/inset axes, figure titles, ticks, legends, annotations and all visible Text artists. `python scripts/audit_plot_qa.py draw.py --out qa.json` executes a trusted, idempotent draw script; it must not contain unrelated writes or prompts. Alternatively import `audit_figure(fig)` without re-executing the script. The checker uses rendered display coordinates, not mixed data/axes coordinates.
3. Read the JSON: overlap and line/patch-path crossing candidates are heuristics, not authoritative defects. Glyph checks use the text's actual font properties and declared fallback candidates; unknown font/math/TeX coverage is **incomplete**, never pass. Investigate candidates against z-order, intended labels-in-boxes and actual pixels. A clear programmatic subset does not mean “safe to ship.”
4. Inspect the final rendered image for label/element correspondence, clipped text, connectors through boxes, balanced density, meaningful axes/units and visible CJK/math glyphs. Record visual coverage explicitly; if unavailable, deliver only with an incomplete-verification statement. Re-render and re-audit changed outputs, then identify final files/hashes.

## Variants and triggers

- **matplotlib-figures** — “画图 / 生成科研图 / mechanism schematic / PFD / bilingual plot”: build using this core, retain editable generator, PNG and SVG. For hand-drawn diagrams use excalidraw; for animation use manim-video.
- **matplotlib-plot-qa** — “after rendering / overlapping / misaligned / messy figure”: start at step 2 and audit every figure/axes, then repair layout. Read [layout heuristics](references/layout-rules.md) for pointers, labels inside components, channel rows, distinct power/signal rails and font hierarchy.

The automated checks do not prove scientific correctness, complete font fallback behavior, visual clarity or all occlusion relationships. Collections/images and complex clipping need visual inspection. Retry delivery of the same verified file through wechat-delivery if transport fails; do not regenerate correct content merely to resend.
