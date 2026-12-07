# Lab-talk design preferences

These are inherited user defaults, adjustable to the current audience. Maintain readable contrast.

## User's design defaults (explicit corrections — start here)

- **Expand, never compress.** A crowded slide means the deck is too short.
  The user rejected a content-dense 2-slide deck and asked for 7+: one
  concept per slide, generous whitespace.
- **Low-contrast, soft palette ("养眼").** Near-white background, soft
  dark-gray text (never pure black/white), desaturated pastels for
  color-coded blocks. See the verified palette in
  `references/palette-and-deck-structure.md`.
- **Softer lines & minimal borders ("线条更柔和").** On any "make it
  simpler/softer" restyle pass: connector lines thinner (1.0–1.25 pt) and
  muted (module's low-saturation accent, never a strong line); card
  borders removed or made barely-there (let the pale fill separate blocks,
  not a dark outline); gentler rounded corners; quadrant fills made even
  paler (colour as a quiet hint, not a strong block). Strip wording to the
  essential one-liner — the speaker's voice carries the detail.
- **No footnote-style small text.** Only necessary content; drop 9–10 pt
  gray annotation lines. (Mini structure diagrams and one muted
  one-liner under a diagram are acceptable; running footnotes are not.
  A muted "Examples:" line under a highlight box STILL counts as a
  footnote here — drop it; the insight box already says it.)
- **Per-slide visual verification before delivery** — the user reviews
  decks page by page, so any overflow/glyph defect ships nothing.

## Narrative structure that worked (explainer deck)

For "how X works / why we need X" talks to a technical audience:
1. Definition slide — one box, one analogy, no density.
2. Workflow slide — a numbered pipeline (5 steps max), each card one line.
3. One slide per component, each with the same 4-part narrative:
   **The LLM's limit → The gap → The tool (name / how it works / usage) →
   Small example.** Leading with the capability gap makes each tool feel
   earned instead of listed.
4. Every component slide ends with a **mini whole-system map**: center node
   + all modules; the current module highlighted in its accent colour, all
   others greyed out. Gives "where this fits" at every step.
5. Final slide = the full centre-out map with all modules coloured.
- **Single-term deep-dive slide.** When one term needs unpacking (the
  user's "harness是什么呀" → a dedicated "What is a Harness?" slide
  inserted right after the component it belongs to), keep it a ONE-TERM
  explainer, not a wall: definition sentence → a concrete analogy (e.g.
  engine vs chassis) → 3–4 short "what it does" lines → a highlighted
  insight box with the key takeaway (e.g. "there is no such thing as an
  'agent model' — an agent is just a plain LLM in a harness") →
  `mini_map(highlight=<its quadrant>)`. No examples footnote.
- Reusable helper: a `mini_map(slide, x, y, w, h, highlight)` function in
  the build script renders the greyed map; slide N calls it with its own
  key.

## Talk-framing defaults (AI-for-research talks to scientists)

When the topic is "AI in research":
- Lead with **usefulness + safety**, not capability boundaries. The
  user's correction: boundaries are a safety tip, not the core; the core
  is "not scary, very useful, correct use does not harm the PhD".
- Answer "does this hurt my PhD?" head-on: the AI takes grunt work
  (literature, formatting, batch runs); it does NOT do the judging,
  verification, or new ideas — the three things a PhD trains. One
  operable rule for the audience: *anything that goes into a paper must
  be verified by you.*
- A demo of an AI **failure** (confident wrong answer caught by a check)
  builds more trust than any success demo — prepare it in advance.
- End with one concrete "try this week" action item per listener.
