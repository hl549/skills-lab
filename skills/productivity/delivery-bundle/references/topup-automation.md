# Top-up automation for partially-complete delivery bundles

When a bundle contains runs that are still running, do not promise a
manual "I'll add it later." Automate the top-up into the monitor that
already watches the run.

## Pattern (proven: plume 120s matrix, 8/9 bundled, 9th auto-topped-up)

1. **Reuse the existing progress-monitor cron.** If a cron already polls
   the run's log for the completion marker (e.g. `#### <case> OK ####`),
   add the top-up steps to that same job instead of creating a one-shot.
   Extend its toolset if it needs file writes (e.g. add `file`).
2. **Idempotent guard, first.** On fire, check whether the target's
   large file already exists in the hub (e.g. the AVI). If yes, the top-up
   already happened — skip all work, report nothing. This makes repeated
   fires safe (a 12h monitor will fire many times).
3. **Validate before copying.** Read the new run's validation artifact
   (e.g. `video_validation.json`) and require `status: passed` before
   admitting it into the bundle. Do not admit on file existence alone.
4. **Hard-link large media, copy the small companions** (keyframes,
   poster, metadata, validation, times csv). Verify inode equality.
5. **Update the hub README in the same fire**: bump the run count
   (8→9), remove the "still running / will top up" note, fix the total
   file count and the per-subdir size to actual measured values.
6. **Report only on the state transition** (the fire where count went
   8→9), with the new run's final stats — not on every idle tick.

## Why idempotency matters here
The monitor fires on a fixed interval (e.g. every 12h) long after the run
finishes. Without the existence guard the top-up would re-link/re-copy and
re-report forever. The guard + single-transition report keeps it quiet
after the real event.

## Anti-patterns
- A manual one-shot "remember to add run 9" — forgotten, or done twice.
- Firing the top-up on file-existence alone, without the validation
  status check — admits an incomplete/failed run.
- Reporting on every monitor tick after completion — noise.
