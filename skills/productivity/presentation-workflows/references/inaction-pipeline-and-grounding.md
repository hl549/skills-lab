# In-Action pipeline slide + grounding real examples + logic audit (agent_intro, 2026-10)

Three things learned building the "how an agent works" deck (agent_intro_v3,
`/home/haihanli/ai_talk/`).

## 1. The "In Action — how a real pipeline works" slide

When a deck must show a concrete agent/pipeline in operation (here: a
paper-searching run), stack THREE layers so the framework reads at a glance
(the user explicitly asked: "接口用的啥，怎么实现的判断，每一步有哪些 LLM
的参与"):

1. **Compact horizontal pipeline strip** — one node per stage, each labelled
   with its real input/output number ("1,759 candidates", "281 kept"). Keep
   node count to 5.
2. **LLM badges only on model-calling stages** — a small accent-coloured
   "LLM · <stage>" badge placed ONLY under the stages that actually call the
   model. Deterministic-code / pure-API stages get NO badge. This is the
   single clearest signal: "where the model is vs isn't" in one look.
   (Node fill colour alone is NOT a reliable LLM indicator — a stage can be
   purple-filled and still be pure code; rely on the badge.)
3. **Per-stage detail table**, two columns:
   - "How each step works" — the real mechanism (which API, dedup key,
     scoring rubric, JSON schema, batch size).
   - "Where the LLM is used" — "None — deterministic code" / "pure API
     queries" for non-model stages; the subjective role for model stages
     (bold + accent colour so they stand out).
   End with a one-line "Real run (date): seed → N candidates → M kept →
   output" strip and, if relevant, a data-privacy one-liner ("screening ran
   on the lab's local model — data never left the server").

The real paper-search numbers used (verified): OpenAlex 2-level citation
graph (seed top-25 cites + refs, then their cites) + 8 journals by verified
ISSN over a 10-yr window → dedupe by DOI → local Qwen3.8-27B via vLLM scores
each 0–10 vs the topic rubric (~4 s/paper) → Qwen extracts structured fields
(JSON schema, resumable) → openpyxl builds the Excel. Run: Domingos &
Cardoso 2013 (seed) + volume-change-in-plumes topic → 1,759 candidates →
281 kept.

## 2. Grounding "real examples" in the user's actual files

A recurring trap this session: I labelled the user's bubble-plume solver
"OpenFOAM" (from the compacted summary); the user challenged it
("你确定是openfoam？") and the local `plume20x-data` repo proved it is a
custom **MATLAB** engine (CN fluid step + bubble parcels + pressure
projection), NOT OpenFOAM or any commercial CFD.

Rule: when a slide shows the user's own work (case counts, solver name,
tracked variables, "real run" strips), VERIFY against the actual local
artifacts (repo README, spec JSON, DATA_README, engine source dir) — do NOT
trust the session summary or recollection. Confirm the true counts here:
20× matrix = 20 main cases (W05/W1/W5/W10 × M0p3–M2p0) + 8 W1 parameter
variants (phi0/Ub) = 28 runs; tracked t*, alpha_max. If a number can't be
verified, do NOT invent one — an imprecise "real" figure destroys trust.

## 3. Logic/consistency audit (beyond visual QA) — for 5+ slide decks

Visual checks can't catch cross-slide logic. Run a Codex pass: "audit these
slides, fix logic + errors, list before/after". Real bugs it caught on
agent_intro:
- `→` in a section title read as a "rename" when it meant "contains these
  modules" → switched to `:` and listed both modules.
- "The LLM's limit" over-implied the LLM is always helpless → "The LLM
  alone".
- A label "The tool" applied to things that aren't LLM-called tools (memory,
  verification) → "The components".
- Two slides defining the same loop differently (Gather…Report vs
  think→act→observe) → reconciled: the tool loop is INSIDE Act.
- Same capability (scheduling) on two slides → kept on the deep-dive slide,
  component slide becomes a one-line teaser ("…(next slide)").
- Capability mis-attributed to the wrong module (task-splitting is planning,
  not memory) → removed.
- Over-claim ("a second model proves results") → it only flags issues.
- Redundant compound module name duplicating its quadrant name
  ("Reporting & hand-off" under a "Verification & hand-off" quadrant →
  "Reporting").
