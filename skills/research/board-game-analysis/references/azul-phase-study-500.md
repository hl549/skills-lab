# Azul phase / end-round / top-score study — 500 games (2026-10-05)

Session detail for board-game-ai-agent: the follow-up to
azul-behaviour-study.md. Companion file; SKILL.md workflow item 7 covers
the reusable method.

## Run
- `eval_behaviour2.py` — 500 games PURE MCTS self-play (mcts_mcts),
  12 `multiprocessing.Pool` workers + `imap_unordered(chunksize=1)`,
  0.2 s/move, seeds 100–599 (170×2p / 165×3p / 165×4p). 622 s (~10 min)
  vs ~45 min sequential; 0 truncated.
- Log improvement over the 270-game run: every move records `fac_id`
  (factory INDEX) → exact deterministic replay; plus per-round score
  trajectory (`behaviour2_hist.jsonl`, `history` = [[round, scores]])
  and terminal stats (`behaviour2_term.jsonl`).
- `analyse_phases2.py` — end-round distribution, best/avg winner score
  per (n, end_round), phase stats, top-game exact replay →
  `phase2_report.json`. Commit f92b2a0.
- Report: `phase_top_report.md` (conclusion-first; 270 + 500 games).

## Results
- End-round: ~90% of games end round 5 (game ends when any player
  completes a horizontal wall row; each wall row gains ≤1 tile/round, so
  5 is the theoretical minimum). 4p ends r6 ~17.6% of the time vs ~11%
  for 2/3p — 4p players avoid being the one who seals a row.
- Later end-round = higher score: 2p winner mean r5 66 → r6 88 →
  r7 125. Best single score 125 (2p, ends r7, seed 245): last round +78,
  wall 22/25, 3 full columns + 3 full colours + 3 full rows all at once.
- 3p top 103 (seed 434, r5); 4p top 109 (seed 574, r6, 0 floor tiles).
- Top-game commonalities: floor tiles ≈ 0; 1–3 full colours (+10 each);
  2–3 full rows + ≥1 full column (+7); last-round delta is the biggest
  (+56/+57/+78); wall 19–22/25.

## Methodological correction (important for future mining passes)
- 270-game MIXED data showed winners "pick full-4-tile / ≥3-colour
  factories more in the endgame" (1.75×). 500-game PURE self-play
  DISPROVES this (0.48 vs 0.49 ≈ 1.0×): it was strong-vs-weak strategy
  confound, not a per-move signal.
- Only stable per-move winner-vs-field signal in pure self-play: LOW
  FLOOR RATE (opening 0.07 vs 0.10, endgame 0.03 vs 0.04).
- Rule: mine per-move behaviour signals from PURE self-play only; mixed
  matchups conflate strategy strength with per-move choice. Board
  structure (full columns/colours) is cumulative, not per-move.

## Reusable recipes
- Exact replay: `Game(n, seed=seed)` then re-apply logged
  (src, fac_id, color, line) moves via `game.step(...)`; assert final
  scores == recorded CSV before dumping the board.
- Parallel batch: worker fn takes (n, seed) tuple, returns JSON strings
  (moves/terminal/history) + meta; `Pool(N).imap_unordered(fn, jobs,
  chunksize=1)`; merge in the parent. Fresh non-overlapping seed ranges
  per run.
- Phase slicing: opening rounds 1–3; midgame 4..end-1; endgame final
  round. Compare winner vs field on: center-pick rate, factory distinct
  colours (3/4), full-4-tile factory, completes-line, floor rate,
  short-line (L0/L1) placement.

## Pitfalls hit (this run)
- Replaying the 270-game log failed: factory picks logged only by
  size+distinct (multiple factories match) → ambiguity; time-budget
  MCTS is nondeterministic so re-running is not an option. Fix: log the
  factory INDEX.
- Deleted `replay_top.py` while a script importing it was starting →
  `ModuleNotFoundError` ~10 s in. Inline shared helpers (dump_board,
  NAMES) instead of cross-script imports for throwaway scripts.
- Pyright false positives: regex `.group()` on possibly-None match;
  `+` on possibly-None after early-continue guards. Document the
  invariant; don't add dead guards.
- CSV scores column is a JSON list with spaces (`[58, 38]`) — parse with
  `re.search(r"\[([^\]]*)\]", line)` + split, not naive comma split;
  winner is `parts[-2]` (elapsed is last).
