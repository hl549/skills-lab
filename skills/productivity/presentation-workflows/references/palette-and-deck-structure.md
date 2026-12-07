# Verified low-contrast palette + deck structure (agent_intro v2, 2026-10)

Palette that passed per-slide vision review as "low-contrast, soft, 养眼":

- Slide background: `#FAFBFC`
- Main text: `#3B414C` (soft dark gray); secondary/muted: `#767E8A`
- Center LLM node: fill `#4C566A`, text `#F4F6FA`
- Quadrant pastels + accent text colours (light, low saturation):
  - Information gathering (blue):   bg `#EAF1F9`, accent `#7E9EC2`
  - Memory (purple):                bg `#F0ECF6`, accent `#9A8FC0`
  - Execution & skills (green):     bg `#EAF4EE`, accent `#7FA98B`
  - Verification & hand-off (orange): bg `#F8F1E9`, accent `#C39A76`
- Grey-out state (mini maps, non-highlighted modules): fill `#EEF0F3`,
  text `#9AA1AB`
- Font: Calibri; titles 28–30pt, section labels 13–14pt, body 12–13pt.
  Host preview substitutes Carlito — verify glyphs (see SKILL.md render
  pitfalls).

## 7-slide explainer structure (the one that shipped)

1. Definition — one highlight box + one muted analogy line.
2. Workflow — 5 numbered pipeline cards (Gather / Synthesise / Act /
   Verify / Report), one line each, arrows between; one muted "it's a
   loop" line.
3. Tools (information gathering) — 4-part bands: LLM limit (no hands) →
   gap → tool (Terminal / File I/O / Browser & APIs, how it works, usage)
   → small example. Footer: `mini_map(highlight="gather")`.
4. Memory — limit (compacted context, no yesterday) → gap (re-explaining)
   → tool (short-term / long-term) → example. `mini_map("memory")`.
5. Skills / SOPs + Harness — limit (no lab SOPs, no scheduling) → gap →
   tool (procedural memory + chassis) → example (overnight batch run).
   `mini_map("execute")`.
6. Verification + Reporting — limit (fluent ≠ correct, fabricated
   citations) → gap (trustworthy results, hand-off) → tool (tests /
   benchmarks / dimensional checks / second-model cross-check / human
   gate + report push) → example. `mini_map("verify")`.
7. Full centre-out map — LLM center ("text in → text out · understands,
   plans, generates · no hands, no yesterday") + 8 modules in 4 coloured
   quadrants, arrowed connectors per quadrant colour.

## mini_map helper contract

`mini_map(slide, x, y, w, h, highlight)`: small whole-system schematic —
center LLM node + 4 quadrant tiles (gather / memory / execute / verify),
straight connectors with small arrowheads from each tile to the center.
The `highlight` tile renders in its accent colour; the other 3 use the
grey-out state. Reused on every component slide so the audience always
sees "where this fits".

## v3 increment (shipped final, 2026-10): 8-slide + softer lines

User's follow-up asks: add a dedicated **harness** explainer slide, and
make the whole deck **simpler + lines softer** ("线条更柔和"). Applied
deck-wide, verified per-slide:

- **8 slides**: the v2 seven, plus a "What is a Harness?" single-term
  deep-dive inserted as slide 6 (right after "Execution & skills", the
  component the harness belongs to). See the single-term pattern in
  SKILL.md.
- **Softer-line parameters** (Codex `build_agent_intro_v3.py`):
  - connector line width `1.0` pt (was ~1.5); connector colour = each
    module's low-saturation accent for the selected tile, else a muted
    grey (`LINE_COLOURS[key] if selected else GREY_LINE`); arrowheads kept
    small/understated.
  - title accent bar softened ~30% toward the background
    (`soften(accent, 0.30)`) and made thinner.
  - module/quadrant card borders removed or made barely-there — pale fill
    does the separating, not a dark outline; gentler rounded corners.
  - quadrant fills made paler; wording cut to one-liners (e.g. Tools card
    is just `Terminal / File I/O / Browser & APIs`, no long "how it works"
    sentences — the speaker carries the detail).
- The v2 palette above still holds; v3 only thins lines, drops borders,
  and paler-ifies fills. Keep the `no footnote` rule: the v3 first pass
  left a muted "Examples:" line under the harness insight box — that
  counts as a footnote and was removed (the insight box already states it).
