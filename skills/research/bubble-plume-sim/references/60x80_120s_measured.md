# Historical reference status

Unverified (2026-10-28): inherited project observations, not current host/run state. Reconcile dates, commits and logs before relying on results or paths.

# 60×80 / 120 s matrix — MEASURED runtime (2026-10-17 evening)

Supersedes the step-count estimate in `run_environment_and_20x_baseline.md` (and the
`214 steps/t*` formula in SKILL.md) for the 280×260 / 120 s matrix. Those predictions
were ~3–6× too high because dt is run-setting-specific, not a universal constant.

## Measured (live, 8-way parallel, 280×260)
- **s/step ≈ 0.45–0.55** (Δelapsed/Δsteps over a quiet log span). Historical
  single-process baseline on this box was 1.0–2.05 s/step.
- **dt ≈ 0.011–0.028 t*/step** (i.e. ~36–88 steps per t*), from log-line Δt*/Δsteps
  per case. Ub changes dt: Ub 8 mm/s gives the SMALLEST dt (0.011–0.012 → most steps);
  Ub 1 mm/s gives the largest dt (0.025–0.028 → fewest steps).
- **Total steps per case ≈ 130k–310k** (NOT the 570k–984k the 214-step/t* formula gave).
- **Total wall-clock ≈ ~2–4 days**; the pool's slowest case (a Ub 8 mm/s / high-phi0 run)
  dominates because MAXW=8.
- A/B: PASSED — backup engine vs optimized engine **bit-identical** (separate MATLAB
  processes, smoke-CN). Optimization (commit `630b51c`) is now validated.

## How to measure (do this for any future engine/grid change)
Each worker log line (`logs_60x80/plume20x_<case>.log`) is:
`t*=X/t*_end  steps=N  parcels=P  max|div u|=..  elapsed=Es`
- steps/t* = Δt* / Δsteps over ~20 lines.
- s/step = Δelapsed / Δsteps over the same span (use a quiet span, not the first lines
  which include MATLAB startup).
- Confirm `max|div u|` stays ~1e-10 and no NaN before trusting timing.

## Tracking a running pool
- Live workers: `pgrep -c matlab` (subtract 1 for the pool launcher).
- Per-case s/step + progress: tail each `logs_60x80/plume20x_<case>.log`.
- Launches/retries/completions: `pool_9_120s_console.log` (lines `start` / `retry` /
  `finished` / `giving up`).
- 9th case starts only once a worker frees (MAXW=8) — do NOT assume all 9 are live at
  t=0.
- Completion summary: `review/pool_9_120s_summary.json` (`done_at_minutes`, `ok`,
  `failed`, `retry`).

## dt is NOT a universal constant — pitfall
The 20× W1 matrix (60 s, Ub 6 mm/s, 220×200) measured dt ≈ 0.0047 t* (214 steps/t*).
The 60×80/120 s matrix (Ub 1/3/8 mm/s, 280×260) measured dt ≈ 0.011–0.028 t*. Same
engine, same CFL rule, very different dt — so **always measure steps/t* for the actual
run before reporting wall-clock**; never carry the 214 constant into a new spec set.
