# Results-vs-paper diagnosis & 11-09 process-death incident (2026-11-10)

Full write-up: `plume-video-work/review/diagnosis_20261110.md`. Condensed
below because both items change how runs are launched and judged.

## 1. "All gates passed" does not mean morphologically valid

All 8 verified 120s runs pass conservation gates (div ≤4.2e-10, gas
budget ≤3.9e-10), yet against the source paper (Caballina, Climent &
Dusek 2003, PoF 15:1535 — the engine's stated source,
`reference/1535_1_online.pdf`) the plume morphology is wrong. The verify
gates check conservation only; they cannot catch shape errors.

Diagnosis method that worked:
1. `vision_analyze` keyframes from a run dir
   (`frame_0001/1801/3601.png`, poster) — describe shape, width growth,
   top behavior, asymmetry, artifacts.
2. Extract the paper's figure pages with
   `pdftoppm -png -f <p> -l <p> -r 110 1535_1_online.pdf` and read each
   with vision; the caption pages for Fig.1/3/4/7/8 carry the reference
   morphologies. (Page 5 is equations only; morphologies are on
   ~pp. 7–9 of the PDF.)
3. Cross-check quantitative diagnostics from the delivery package
   (`figures/<case>/fig1-5.png` — axis velocity vs height, u(x) profiles,
   bubble-width vs entrainment-width vs height).
4. Read the actual domain setup in the driver
   (`run_60x80_case.m`: 60×80 cm = 50×800 L0) and the top-boundary
   implementation (`grid.m` free-slip top, `sample.m` zero top gradient,
   `particle_boundary.m` removes parcels crossing the top).

Findings (evidence-ordered):
- **S1 top-wall contamination (both batches).** Cap speed ≈0.3·Up; with
  Up=√(φ0·g·L0)=3.13 cm/s at φ0=0.10 the plume cap reaches 80 cm in
  ~80–90 s, so the last third of a 120 s run lives in boundary
  interaction. Frame at t=120 s shows a flattened dense horizontal band
  at the top, liquid flowing laterally, and the plume spanning the full
  domain width — in the paper the plume NEVER spans the domain
  (max ~4–5 L0 vs domain ~24 L0, centered narrow column + side
  downdrafts). The 20× batch shows the same signature in diagnostics:
  axis velocity peaks at ~21 cm then collapses within 10 cm;
  entrainment half-width plateaus against the domain edge. Candidate
  fix (pending user decision): open outflow at the top, or taller
  domain (150–200 cm); touch points: grid.m (top Laplacian template),
  sample.m, particle_boundary.m, pressure BC.
- **S2 phi015_Ub8e3 crashes at the model boundary (deterministic).**
  Local alpha reaches 0.5135 > alpha_limit=0.5 at t*=4574.68 (99.4% of
  the run); failed attempts fail1/fail2 die at the identical point. The
  thin-gas / point-bubble assumption breaks there — a restart cannot
  fix it; only raising alpha_limit (changes model semantics) or
  dropping the case can.
- **S3 most of the 20× matrix is outside the paper's validated range.**
  Paper validation ~Gr0=100–5000 (Fig.3 self-similar profiles,
  Fig.5/6 transition correlation). With ν=1e-5: W05 column
  Gr0≈0.1–1.2, W1 ≈2.5–50, W5 ≈250–1225 (in range). 10 of 15 cases
  have Gr0<50 — flag them "below validated envelope", don't report
  their numbers as validated.
- **S4 reconstruction differs from the paper and was never calibrated.**
  Liquid: SSPRK3 + explicit viscosity (paper: RK advection +
  Crank-Nicolson). Particles: exact expm1 update (paper: 4-stage RK
  subcycling). Perturbation: random parcel injection (paper unspecified).
  MODEL.md admits no full-sweep reproduction validation exists and no
  engine-vs-paper quantitative anchor (cap trajectory, meander
  amplitude, transition height) has ever been produced. A Fig.4-case
  calibration run (L0=1 cm, φ0=5%, ν=1e-5, Gr0=4900) is the prerequisite
  before tuning anything else.

## 2. Process-death incident (2026-11-09 20:28) — worker scope is NOT systemd

The pool + worker were launched inside a hermes worker scope
(`hermes-worker-proc_dddaf0a8b3be`). When `hermes-gateway` (systemd)
failed and auto-restarted at 20:28:06, systemd stopped the worker scope
along with the pool master and the in-flight case worker. The pool is
not a systemd service, so nothing respawned it → clean log truncation,
no crash record, no OOM, no restart in journal. No pool retry 3/3
because the pool itself died, not the case.

Diagnostic trail that identified this:
1. `ps -ef | grep -i matlab` → nothing; last log line mtime 20:28,
   ~15.7 h stale.
2. `journalctl --user -u hermes-gateway` around that window →
   Failed→started (auto-restart).
3. `journalctl -u hermes-worker-proc_*.scope` → scope stopped at the
   same instant; check `last`/`dmesg` for OOM/panic (absent here).
4. Cross-check: other non-systemd user processes from the same scope
   died too (the local vLLM server restarted in the same window —
   consistent with a scope-level kill).

Rules:
- Long MATLAB pools must be treated as **unsupervised**: a hermes
  gateway restart or scope kill silently kills them. Verify liveness
  from the monitor (worker count via `pgrep -af <case>`) AND alert on
  worker-death-with-no-OK-marker, not just on "no OK marker yet".
- Restartability was a trap: this case has
  `checkpoint_seconds=120s` == full run duration, so `checkpoint.mat`
  holds only the t=0 state (81 KB). The 239 files in `snapshots/` are
  visualization snapshots (u/v/alpha/parcels) and are NOT resumable
  (no RNG/parcel-budget state; `resume.m` needs full state). A restart
  meant ~4 days re-run that would crash again at the same t* (S2).
  Lesson: set `checkpoint_seconds` to a fraction of the run; and for
  deterministic model-boundary crashes, fixing the crash requires a
  model/parameter change, not a relaunch.
