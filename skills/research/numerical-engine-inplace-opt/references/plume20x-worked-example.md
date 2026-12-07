# Historical reference status

Unverified (2026-10-28): inherited project observations, not current host/run state. Reconcile dates, commits and logs before relying on results or paths.

# plume20x worked example (2026-10-17)

Concrete instantiation of SKILL.md for the bubble-plume engine. Use `bubble-plume-sim`
for engine internals; this file is the optimization/verification record.

## What was done
- Engine optimized in place in `~/plume-video-work/engine/` (commit `630b51c`): DBG
  per-step `fprintf` capped behind a flag (default off), `coupling.m` per-step sparse
  rebuild → cached triplets + column scaling, `sample.m`/`deposit.m` persistent buffers,
  dt-aware Helmholtz preconditioner behind a **default-OFF** Tier-2 flag.
- Byte-identical backup: `~/plume-video-work/engine_backup_pre_opt_20261017/`.
- Reviewed the git diff of every numerically sensitive file by hand; confirmed each Tier-1
  change is bit-exact-by-construction.

## A/B verification — PASSED (bit-identical)
`server/opt_ab.m` / `opt_ab_run.sh` / `opt_compare.m`: OLD engine (backup) vs NEW engine,
separate MATLAB processes, smoke case, Tier-2 off. Saved final state + history + snapshot
+ checkpoint compared bit-for-bit (NaN bits included). **Result: identical.** The
optimization is numerically validated as of 2026-10-17 (this clears the earlier
"not yet validated" status).

## Production-grid benchmark (in progress at handoff)
`server/bench_prod_ab.m` — 280×260 grid, phi0=0.10, Ub=3e-3 (middle case), tEnd=30 t*
(~2200–2700 steps). Run OLD first, then NEW, each in its own process, under the 8-worker
matrix load (expect ~0.54 s/step OLD under that contention; single-load numbers will be
better). Fix applied mid-run: `addpath` dir + `which()` assert must use `fullfile`
(absolute); spec filename is `plume20x_1mm_phi010_Ub3e3.json`.
**The measured speedup is only meaningful from this production-grid pair, not the
smoke-grid A/B (which showed ~4%).**

## Measured dt on the LIVE 280×260 grid (from running logs, 2026-10-17)
`dt = Δt*/Δsteps` over the last two log lines, per case:

| case            | t*_end | dt (t*/step) | est. steps | s/step (8-way) | eta  |
|-----------------|--------|--------------|------------|----------------|------|
| phi005_Ub1e3    | 2656   | 0.0184       | ~145k      | 0.500          | ~19.5 h |
| phi005_Ub3e3    | 2656   | 0.0135       | ~196k      | 0.459          | ~24.4 h |
| phi005_Ub8e3    | 2656   | 0.0084       | ~315k      | 0.532          | ~45.9 h |
| phi010_Ub1e3    | 3757   | 0.0247       | ~152k      | 0.443          | ~18.2 h |
| phi010_Ub3e3    | 3757   | 0.0140       | ~268k      | 0.473          | ~34.6 h |
| phi010_Ub8e3    | 3757   | 0.0091       | ~415k      | 0.526          | ~60.0 h |
| phi015_Ub1e3    | 4601   | 0.0248       | ~185k      | 0.443          | ~22.2 h |
| phi015_Ub3e3    | 4601   | 0.0144       | ~319k      | 0.486          | ~42.4 h |
| phi015_Ub8e3    | 4601   | (pending — 9th, waits for a free slot) |

Key takeaways:
- dt on the live 280×260 grid is **0.008–0.025 t*/step**, NOT the ~0.0047 t*/step
  implied by the older 220×200 baseline. That is ~3–5× fewer steps than the pre-launch
  estimate (`214 × t*_end`).
- Corrected matrix wall-clock ≈ **~2–2.5 days** (slowest case ~1.2–2.5 days), not the
  ~2 weeks the stale dt had implied.
- dt drops with Ub (bubbles advect faster → smaller CFL dt) and rises with phi0.

## Process-counting lesson (observed live)
`pgrep -c matlab` reported 1 while 8 workers were actually running. Each worker is a
nested `MATLAB -nodisplay ... -batch cd(...run_60x80_case('...'))` with `Xvfb`/`fluxbox`
children; `comm` is uppercase `MATLAB`. Count by the batch string instead (see SKILL.md).

## Launch recipe (for the record)
- Mount: `sudo mount -t ntfs-3g /dev/nvme0n1p4 /mnt/shareddata` (user must run; local
  NTFS partition, not a network share; not auto-mounted after reboot).
- Pool: `env MATLAB_PREFDIR="$PWD/.runtime" /mnt/shareddata/softwares/MATLAB/R2026a/bin/matlab
  -nodisplay -singleCompThread -batch "addpath('server'); pool_9_120s();"`
  (MAXW=8, retry=3, done-marker `#### <case> OK ####` in the case log).
- Logs: `~/plume-video-work/logs_60x80/plume20x_1mm_<phi0>_<Ub>.log`; each log line has
  `t*`, `steps`, `parcels`, `max|div u|`, `elapsed` — the dt/s-per-step source of truth.
