# Azul behaviour study — 270 games (2026-10-03)

Session detail for the board-game-ai-agent umbrella: multiplayer evals and
the "what should humans do" mining pass.

## Runs (all in /home/haihanli/azul, git commits c1926ea, f593044, c55e8e9,
0282f99)
- `eval_multi.py` — 2/3/4p × {complete, biggest, random} × 10 seeds,
  seat = seed % n, 0.2 s/move → `mcts_multi.csv`.
- `eval_multi2.py` — fresh seeds 10–19 vs complete at 0.2s and 0.4s (4p),
  plus 3p seeds 10–19 → `mcts_multi2.csv`.
- `eval_behaviour.py` — 2/3/4p × {mcts_complete, mcts_biggest,
  mcts_mcts} × 30 seeds, 0.2 s/move; logs EVERY move to
  `behaviour.jsonl` (source C/F, color, line 0-4/5-floor, legal-set size,
  factory size/distinct, completes-a-line flag, round) and terminal board
  stats per player (`full_cols`, `full_colors`, `hor`, `floor_n`,
  `lines_done`, `distinct_wall`, `wall_tiles`). 270 games, 19598 moves,
  0 truncated.
- `analyse_behaviour.py` — score table, winner-vs-field terminal profile,
  move-shape fractions, per-round time-slices, Pearson r → prints +
  `analysis_report.json`.
- Deliverables: `human_lessons.md` / `.html` / `.pdf` (6 pages) —
  conclusion-first human play guide; `render_lessons_html.py` mini MD→HTML
  (inline bold/italic/code) + WeasyPrint.

## Key numbers
- vs complete, 20 seeds each: 2p 50.7 vs 33.1 (26W-1D-3L); 3p 48.2 vs
  39.4 (14W-1D-5L); 4p 41.5 vs 39.4 (12W-8L). Advantage shrinks with
  player count.
- 4p first batch (seeds 0-9) was 4W-6L; fresh seeds 10-19 → 8W-2L;
  combined 12W-8L. The "systematic loss" was seed noise — always re-run
  before concluding.
- 4p at 0.4s/move: mean did NOT rise (43.7 vs 32.7 for strongest opp,
  but own mean flat) → eval-limited, not compute-limited. Self-interested
  absolute-score backup under-weights denial vs strong opponents.
- Winner profile (self-play, cleanest): full columns 4p 1.13 vs 0.59
  (~2×); full colours 2.4–5.6×; wall tiles slightly MORE for winners
  (1.08–1.14×) — structure, not quantity.
- Mixed data: full_cols ↔ score r = 0.58–0.67 (top); floor rate winners
  4.6–9.4% vs field 8.4–11.8% (gap grows with players); per-round gap
  opens at rounds 4–6 (field floor rate r5-r6 13–19% in 2p vs winners
  3–5%).
- 2p self-play: second-player edge (p0 17W-12L) — first player pays the
  "open a line with no adjacency" cost.
- Human guide (ranked): 1) plan target columns per colour (column =
  +7, top correlate); 2) chase 4/5 columns; 3) concentrated colour set
  (+10); 4) floor only when a tile won't be used within ~3 rounds;
  5) complete pattern lines when possible (rollout policy quality);
  6) prefer short lines 1-2; 7) don't overpay for the first-player
  marker in 4p.

## Pitfalls hit (see SKILL.md pitfalls 7-9)
- Unquoted JSON list columns in CSV broke DictReader; fixed with a
  bracket-anchored regex.
- int-vs-str join-key mismatch silently emptied the winner set (all
  winner stats NaN); caught by the "winner fraction ≈ 1/n" sanity gate.
- Per-player W-D-L was first computed over the whole matchup group
  (totals 120 in a 30-game group) — must filter to the player's own
  records.
