---
name: board-game-analysis
description: Use when analyzing game odds or building game AI.
version: 2.0.0
metadata:
  aliases:
  - board-game-probability-analysis
  - board-game-ai-agent
---


# Board-game analysis

## Shared rule/evidence and engine-validation core

1. Establish game edition, components and house rules from the user's copy and official/authorized rulebook. Save source URL/date/page and unresolved differences. Digital implementations are leads, not rule authority. For scanned rules use ocr-and-documents. Do not generalize a particular edition's deck/values to all editions.
2. Model an explicit deterministic state transition engine: legal moves, scoring/termination, round boundaries, card consumption, information revealed and RNG state. Save a versioned rule/config record. Python 3.10+ is enough for the bundled simulation; search adapters must match the actual engine. Run `--help` from this skill root and record version, seed, trials/budget.
3. Verify invariants, tiny exhaustive cases and an independent reference/analytic result. Test clone isolation and replay determinism. Compare state, legal actions and scores across complete games; report sample coverage, not universal equivalence. Cross-round depletion/artifact additions must persist where rules require them.
4. Quantify uncertainty: for independent trials use sample mean and standard error `s/sqrt(n)` with an appropriate interval; for binomial/rare events use Wilson/exact intervals (zero observations do not prove zero probability). Correlated rounds need game-level independent replicates or block estimates. A fixed 0.1% relative difference is not proof of a bug; investigate a discrepancy relative to sampling error, multiple comparisons and model assumptions, then repeat with independent seeds.
5. Save configuration, data, script/commit, seed ranges, per-run metrics and uncertainty. Conclusions lead the report; include derivation/method and limitations, followed by compact chat summary if delivering. Independent code review/commit is only part of the workflow when requested.

## Variants and triggers

### board-game-probability-analysis — EV, round length and distributions

Derive combinatorial results first where possible, then compare simulated distributions/means. Separate rounds-per-game from actions-per-round. Compare player counts and declared policies, including an extreme baseline appropriate to that game's rules (a “never leaves” policy is not universally zero income). Use [exact first-repeat combinatorics](references/exact-first-repeat-combinatorics.md), [Incan Gold edition data](references/incan-gold.md) and `scripts/incan_gold_sim.py --players 4 --trials 20000 --seed 1`; `--tol` in that simulator is a player-policy risk tolerance, not a statistical correctness tolerance. Reconcile challenged rule triggers with source text and independent computation.

### board-game-ai-agent — MCTS, self-play and benchmark strength

Only build search on a validated engine. Use [MCTS template](templates/mcts_template.py): lazy expansion (one untried action at a time), selection while fully expanded/nonterminal, clone per child/rollout, explicit legal-action and step budgets. Select multi-player utility/backup for the actual objective/opponents; per-player score backup is one baseline, not universally optimal. Round-scoring games need rollout/evaluation that values unfinished plans correctly; compare full rollouts before trusting a shallow heuristic.

Check root-child visits, iterations and rollout latency before tuning; identical outcomes across changed value schemes can indicate broken selection. Profile deepcopy versus an isolated manual clone instead of assuming a fixed speedup. Use fixed `max_iters` for reproducible comparisons, timed budgets for measured play. Evaluate both seats, at least a small multi-player case, fresh seed ranges and a budget curve; report W/D/L, score difference and confidence intervals. A minimum seed count is a smoke test, not proof of strength.

Tournament tables and open agents are baselines only under comparable rules, opponents, hardware and budgets. Historical scores in [Azul search](references/azul-search.md), [behavior study](references/azul-behaviour-study.md) and [phase study](references/azul-phase-study-500.md) are dated project observations, unverified on this host (2026-10-28); a higher average score alone does not establish beating a champion.
