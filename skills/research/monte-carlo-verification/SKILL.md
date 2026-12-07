---
name: monte-carlo-verification
description: Use when verifying expected-value claims via simulation.
version: 1.0.0
metadata:
  hermes:
    tags:
    - monte-carlo
    - numpy
    - simulation
    - statistics
    - verification
---


Preflight Python 3.10+ and a project environment with pinned NumPy (record the resolved version). Read the bundled script --help, preserve seeds/config and raw counts; independently recompute the mean/variance and analytic reference from saved output. Timeout/truncation remains incomplete. Host-specific terminal observations below are historical, unverified (2026-10-28); use the current execution contract.

# Monte Carlo verification of statistical claims

For "on average how many trials until X" / "verify this formula by simulation" tasks: the analytical derivation IS the answer; the simulation is the cross-check. Never let a timed-out simulation block delivery of the analytic result.

## Workflow
1. **Analytical first.** Set up state equations (E_i = expected additional trials from progress i), solve the linear system, deliver that.
2. **Vectorized MC cross-check.** Profile the actual workload; vectorization may improve speed, but Python loops are valid for small or complex cases. Vectorize the state machine instead — hold `state` (int8, shape N) and `counts`; per iteration draw ONE column of randoms, update every live sample via numpy advanced indexing `auto[state[idx], toss]`, break when all samples finish. N=400k finishes in seconds.
3. **Fixed seed** (report it). Estimate sample variance and report standard error s/sqrt(n) for independent replicates with an appropriate confidence interval. Compare the analytic value with that interval; a fixed relative-error threshold does not rule out variance. Use independent seeds and game/block-level replicates for dependent samples; rare events need binomial/exact intervals and enough observed events. Zero observed events is not proof of zero probability.
4. **Anchor on known cases** before trusting the code — e.g. fair-coin patterns: HT=4, HHT=8, HTH=10, HHH=14.

## Pitfalls (Hermes terminal)
- Inline `python3 -c '...'` whose code contains shell-special characters (`&`, `$`, backticks) gets mis-detected by the terminal tool's background-operator sniffing and dies with exit -1. For anything beyond a two-liner, write the script to `/tmp/<name>.py` and run `python3 /tmp/<name>.py`.

## Linked files
- `scripts/mc_pattern_wait.py` — re-runnable probe: vectorized waiting-time MC for coin patterns (HT/HHT/HTH/HHH).
- `references/coin-pattern-waiting-time.md` — worked example (HTH=10): state equations, the general self-overlap formula, and expected script outputs.
