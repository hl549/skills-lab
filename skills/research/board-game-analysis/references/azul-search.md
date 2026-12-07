# Azul search layer — session detail (2026-10-02)

Session-specific detail for the board-game-ai-agent umbrella. Keep this file
task-focused; the SKILL.md carries the reusable method.

## Workspaces
- Engine + search: `/home/haihanli/azul/` (git-tracked).
  - `azul_engine.py` — validated engine; `Game.clone()` added this session.
  - `search.py` — `MCTSPlayer` (lazy expansion, full rollout,
    self-interested backup, floor-move pruning, `max_iters`).
  - `test_search.py` — 8 checks (clone isolation, twin-clone sync, legality,
    reproducibility via max_iters, full-game vs heuristic).
  - `eval3.py` / `eval4.py` — dual-seat A/B + stability + budget curve.
  - `tournament_code_analysis.md` — user-facing report (conclusion first).
- Reference repos: `/tmp/azref2/`
  - `Azul-MCTS-AI` — the reference (Diamond_Three, 2020 tournament team).
  - `azul` (bkase) — Rust + AlphaZero + MLX (second reference).
  - `ceramic` (Swynfel) — C++ engine, Python API (third reference).

## 2020 Azul AI tournament — results (verbatim from mgsweet/Azul-MCTS-AI README)
Champion 404Error = the user's remembered "55 pts/game" figure.

| Pos | Team | W | D | L | Games | TotalScore | FinalScore |
|-----|------|-----|---|----|-------|------------|------------|
| 1 | 404Error | 240 | 1 | 27 | 268 | 14755 | 26775 |
| 2 | AlphaAzul | 230 | 4 | 34 | 268 | 14011 | 25591 |
| 3 | Amazing_Azul | 192 | 3 | 73 | 268 | 14703 | 24363 |
| 4 | StaffTeamEasy | 201 | 3 | 64 | 268 | 14163 | 24273 |
| 5 | thisisgroup1 | 180 | 4 | 84 | 268 | 14692 | 23772 |
| 6 | **Diamond_Three** | 156 | 8 | 104 | 268 | **15466** | 23426 |
| 7 | UnionOfThreeCities | 212 | 6 | 50 | 268 | 12662 | 23382 |
| 8 | AutoChess_Queen | 203 | 7 | 58 | 268 | 13055 | 23345 |

404Error pts/game = 14755/268 = 55.05. Diamond_Three = 15466/268 = 57.7
(best total; ranked 6th on win-rate basis; beat 404Error in the final
playoff). **None of the 8 champion-tier teams have public repos.**

There is a second, unrelated event: Toornament "Azul AI Tournament"
(2021-06-01..07, 9 AI bots; final Mark I 3-0 Artificial Dummy) — also closed.
Distinguish the two when citing "the Azul AI tournament."

## What was ported from mgsweet/Azul-MCTS-AI
- Full-rollout MCTS (rollout to game end with a rule-correct policy).
- Move pruning `_simplyMoves` analogue (drop floor-only moves when the legal
  set is large; here: >30 actions).
- The reference's `CalculateFutureReward` (unfinished-line penalty + locked
  column/color bonuses) is ONLY valid at terminal states — do not use it as a
  shallow leaf eval in a round-scoring game.
- The reference uses `AverageQfunc` for descent and `AggressiveQfunc`
  (score difference) for the final tie-break; our build uses the mover's own
  score for both, tie-broken by visit count.

## Verified results (this session)
- MCTS 0.2 s/move vs `complete` heuristic, 2p: seat0 11W-0D-1L, 53.6 avg;
  seat1 9W-0D-3L, 53.8 avg; 3p 6W-0L, 56.0 avg.
- Stability (seeds 10-21, 12 fresh seeds): 10W-0D-2L, 56.2 avg.
- Budget curve (seeds 10-15): 0.1s=49.5, 0.2s=62.0, 0.5s=55.8 → 0.2 s sweet
  spot (NOT monotonic in budget).
- Engine regression after adding clone(): test_engine 27/27, crossval 0
  mismatches (200 games).

## Bugs found & fixed (document in the report with symptom)
1. Selection condition: descended while `children` nonempty → single-path
   infinite descent; root's other actions never expanded. Symptom: all backup
   schemes identical. Fix: descend while fully expanded. 17 → 56+ pts/game.
2. Shallow leaf eval (unfinished-line penalty) inverted search direction.
   Symptom: 0-7 pts. Fix: full rollouts.
3. Minimax-margin backup vs heuristic opponents: overpessimistic. Fix:
   self-interested per-player score accumulation.
