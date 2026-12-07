---
name: numerical-engine-inplace-opt
description: Use when optimizing a numerical engine in place.
---


Preflight the actual engine repo, runtime/compiler and dependencies; record versions, source/input hashes and seeds. External project harnesses named below are examples in the target repo, not bundled helpers; inspect their presence and CLI before invoking. Save a dated project-state record with measured A/B coverage, tolerances and production-grid timing. Bit identity includes explicitly compared state bits under a fixed environment; “by construction” reasoning alone does not prove it.

# In-Place Optimization of a Numerical Engine (with bit-identical verification)

Class: speeding up a custom solver / simulation engine (MATLAB, C/C++, Fortran,
Python) **in place** while preserving its original path, function signatures, and I/O
format — and **proving the numerics did not change** before committing to a multi-day
matrix run. The correctness bar is bit-identity (or a defined tolerance), not "it ran."

## When to use
- The user wants to optimize an existing engine, not port/rewrite it.
- A large batch (matrix of cases, days-long run) depends on the engine being correct.
- A fast "smoke" test exists, but production runs use a larger grid / longer time.

## Workflow (in this order — do not skip steps)
1. **Back up the original engine byte-identical** before any edit. Verify with
   `diff -rq original backup && echo identical`. Keep the original at its original path;
   optimize the live tree in place. Name the backup with a date: `engine_backup_<YYYYMMDD>/`.
2. **Optimize in place** (yourself or via Codex/another agent). Hand the editor hard
   constraints: preserve file paths, function signatures, input/output format, and the
   original mount location. Put risky / algorithm-level changes (e.g. preconditioner
   changes) behind a **default-OFF** flag so Tier-1 (safe) changes stay bit-exact by
   construction and Tier-2 can be A/B-tested separately.
3. **Review the git diff of every numerically sensitive file yourself.** Do NOT trust the
   editor's self-report. Confirm each change is bit-exact-by-construction: e.g. a
   per-step sparse-matrix rebuild replaced by column-scaling of cached triplets (same
   multiply order); a per-step mask/gather eliminated without changing accumulated
   values; a dropped return value that is genuinely unused downstream; a scalar fast
   path whose broadcast is provably equal to the original expression.
4. **Build an A/B harness** that runs the OLD and NEW engines in **separate processes**
   (separate processes avoid package/path-cache cross-contamination) on the same
   deterministic case (same seed + config, Tier-2 OFF), then compares the saved final
   state + history + snapshots + checkpoint **bit-for-bit, including NaN bits**.
5. **Run the A/B. GATE: satisfy the predeclared bit-identity or justified numerical-tolerance contract on tested cases.** A passing A/B clears only its measured case/configuration coverage; inspect invariants and broaden to relevant cases.
6. **Benchmark on the PRODUCTION grid, not the smoke grid.** A smoke grid understates
   the per-step cost of the coupling-matrix / buffer work that dominates at production
   size. Run old and new on the real grid (same case, a short but representative
   duration) to get a true s/step and a true speedup ratio.
7. **Only then launch the full matrix.** Report grid + measured wall-clock to the user
   before launching (standing request for the plume project: report grid density before
   running).

## Runtime-estimation pitfalls (important)
- **Do NOT extrapolate dt or "steps per t\*" across grid resolutions.** A dt measured on
  one grid does not transfer to another. On a coarser effective grid the CFL dt is
  larger → fewer steps. Read dt from the **live log** (Δt\*/Δsteps over the last two
  logged lines) for each running case; then `est_steps = t*_end / dt`,
  `wall = est_steps × s/step`.
- Higher parcel slip velocity (Ub) → smaller dt; higher void fraction (phi0) → larger dt
  (fewer pressure iterations). Estimate **per case**, not one number for the matrix.
- Report a **range** per case, not a point estimate. The **slowest** case sets the
  wall-clock for a parallel matrix.

## Process-counting pitfall
- `pgrep -c matlab` **undercounts** workers: the process `comm` is often uppercase
  `MATLAB`, and each worker spawns `Xvfb` / `fluxbox` / `ServiceHost` children. Count
  real workers by pattern on the batch string:
  `ps -ef | grep "[M]ATLAB -nodisplay" | grep -oE "run_<case>_case\('[^']+'" | sort -u | wc -l`.

## A/B harness pitfalls
- The engine directory passed to `addpath` **and** used in a `which(...)` equality assert
  must be an **absolute** path (`fullfile(...)`), or the absolute `which()` result won't
  equal the relative path and the guard fires.
- `checkpoint_interval` must be **finite** (engines often `assert(isfinite(...))`); use a
  large finite value or the run end, never `Inf`.
- A legacy per-step log (e.g. `fprintf` every step) that the OLD engine always does and
  the NEW engine caps behind a flag is fine to leave ON for the OLD side and OFF for the
  NEW side — that delta IS the optimization, and the physics must still match.

## Verification
- A/B comparison is the gate for declared cases and tolerances; running without error is insufficient.
- A speedup is only meaningful from the **production-grid** benchmark (step 6). A
  smoke-grid speedup (e.g. 4%) is not the production number and should not be reported as
  the headline.

## See also
- `references/plume20x-worked-example.md` — concrete plume20x numbers: measured dt per
  case on the 280×260 grid, historical A/B and timing claims. These conflict with the earlier plume runbook and are unverified (2026-10-28); require dated logs/SHAs before relying on them.
