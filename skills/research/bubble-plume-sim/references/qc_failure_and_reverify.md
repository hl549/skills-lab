# Historical reference status

Unverified (2026-10-28): inherited project observations, not current host/run state. Reconcile dates, commits and logs before relying on results or paths.

# QC failure diagnosis & re-verify (added 2026-10-26, phi010_Ub8e3 incident)

A 60×80 case can run to 100% and STILL be marked failed. The pool driver
(`pool_9_120s.m` `backupLog`) renames the log to `<case>.log.fail<attempt>`
and records it in `review/pool_9_120s_summary.json` — it does NOT re-run
the case. "Failed" here usually means the verification gate tripped, not
that the simulation crashed.

## Diagnosis order

1. `tail logs_60x80/<case>.log.fail1` — look for the `assert` block at the
   end. A `=== <case> done: steps=... mass_err_max=... alpha_max=...` line
   above it means the SIMULATION finished; the failure came from
   `verify_run_video`.
2. Peak location + shape: `runs60x80/<case>/history.csv`. The CSV column is
   **`gas_budget_error`** (the .mat field is `mass_error` — different
   names, same quantity; do not confuse them when grepping). Sort by
   |error|: a transient spike at one t* → re-sim candidate; a monotone
   drift that ends at its maximum → threshold-tightness issue, not physics.
3. Cross-case context: `grep "mass_err_max=" ` across all
   `logs_60x80/*.log` done-lines. If the "failed" case is only ~2–10× the
   worst healthy case and everything else (divergence, NaN, alpha_max) is
   clean, prefer threshold relaxation over a multi-day re-sim.

## Re-verify only (data already complete)

result.mat + frames + video all exist after a finished run; only the QC
gate blocks the case. Re-run just the verifier:

```bash
matlab -nodisplay -singleCompThread -r "addpath('/home/haihanli/plume-video-work/server'); \
  report=verify_run_video('<runs60x80/case>','<videos/case>'); exit"
```

- Decodes all frames (3601 for 120 s @30 fps); took ~40 s wall-clock.
- Writes `videos/<case>/video_validation.json` — read `status`; must be
  `passed`. The report also carries `max_absolute_gas_budget_error` for
  the record.
- `pool_9_120s_summary.json` predates re-verification and will still count
  the case as failed — do not report matrix status from that file alone;
  reconcile with `video_validation.json` + logs.

## Gas-budget threshold history

- Originally `assert(max(abs(r.history.mass_error)) < 1e-10)` in
  `server/verify_run_video.m`.
- **Relaxed to 1e-9 on 2026-10-26** (user approved): worst case 3.89e-10
  (monotone 120 s drift, no spike), next-worst 4.1e-11 → ≥25× headroom.
- All other asserts unchanged: divergence <1e-7, alpha_max < alpha_limit,
  endpoint match, keyframe/interpolation provenance, 1080p decode.
