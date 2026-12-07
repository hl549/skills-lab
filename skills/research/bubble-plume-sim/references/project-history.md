# Historical project snapshot

Unverified (2026-10-28): these inherited observations conflict with the optimization snapshot and are not current run instructions. No referenced external logs/commits were validated during this execution. Reconcile against dated logs before any run.

## Repo

Two trees exist (same engine — use the right one):
- `~/plume-video-work/` — **LIVE run + optimization tree** (systemd `WorkingDirectory`); flat layout: `engine/+plume/`, `server/`, `review/specs_20x/`, `review/specs_60x80/`; holds the engine backup + `opt_*` A/B harness + new driver/pool.
- `~/plume20x-data/` — data + report tree; `code/engine/+plume/`, `specs_20x/`, `delivery/results/<case>/result.mat` (historical, read via h5py), `PLUME_LANG_REPORT.md`.

`~/plume20x-data/` layout (git; raw data under LFS):
- `code/engine/+plume/` — 25 .m physics engine (CN fluid step, bubble parcels,
  pressure projection; `config.m` presets, `scales.m`, `grid.m`, `run.m`)
- `code/server/` — drivers: `matrix_pool.m` (pool), `run_20x_case.m`,
  `run_1mm_case.m` (1 mm source-width cases, fine grid), render/validate scripts
- `specs_20x/` — case spec JSON: `case_name`, `output_directory`, `L0_mm`,
  `phi0`, `Ub`, `alpha_limit`, warmup/observation/sample/snapshot/checkpoint
  seconds, `parcel_rate`, `grid{source_cells, outer_cells, ny}`
- `data/` — one tar per case (121 snapshot .mat + result.mat + config +
  history.csv); `data/DATA_README.md` ★ read before analyzing (units/converts)
- `delivery/` — processed: videos (30 fps 3-view), figures, `results/<case>/result.mat`
- Remote runs write to lab-server paths like
  `/mnt/shareddata/research/bubble_plume/runs/<case>` (see specs).

## Key scales (`engine/+plume/scales.m`)

- `Up = sqrt(phi0·g·L0)`; `tp = L0/Up = sqrt(L0/(phi0·g))` — **depends only on
  phi0** (L0 fixed), NOT on Ub.
- Grid is in L0 units: `half_width`, `height` in L0; source region =
  `source_cells` across L0; `outer_cells` per side with linear stretch;
  `stretch_y`: first L0 has `source_cells` rows then linear growth.
- `dt = min(dt_max=0.04, cfl/maxRate, viscousLimit (off when integrator='cn'),
  target-time)` → in practice CFL-limited: with 0.05 L0 min cell,
  dt ≈ 0.0047 t* → **≈214–215 steps per t*** (verified across 5 cases).
- Therefore `steps ≈ 214 × t*_end`, `t*_end = observation_s / tp`.

## Reading result.mat (MAT 7.3 = HDF5)

No scipy in `~/.venvs/plots` → `~/.venvs/plots/bin/pip install h5py` (installed
2026-10), then read with h5py. `scipy.io.loadmat` is not the path of least
resistance here.
- Scalars: `float(h['result/steps'][...].ravel()[0])` (fields are (1,1)).
- Useful paths: `result/{steps, elapsed_seconds}`, `result/final/t`,
  `result/config/...`, `result/scales/{Up,tp,slip,Gr,db}`,
  `result/history/{alpha_max, half_width, cap, t}`, `result/grid/{xc,yc}`.
- Shape pitfalls: `history/*` arrays are **(ny, nsamp)** — reduce per-row with
  `axis=1`; `grid/yc` is (1, ny+1) → `.ravel()` before indexing (boolean masks
  otherwise raise IndexError).
- Physical units: velocities L0-dimensionless (× Up), positions × L0,
  `t_phys = t* × tp`.

## Runtime estimation (verified recipe, used 2026-10)

1. Baseline: pick a finished case (same L0, comparable phi0); read
   `steps` + `elapsed_seconds` → s/step (expect 1.0–1.7 s/step on the 220×200
   grid; slower phi0 runs are *faster* per step — fewer pressure iterations).
2. New-case steps ≈ 214 × (observation_s / tp(phi0)) — Ub does not change
   t*_end; only phi0 does (tp ∝ 1/√phi0).
3. Wall-clock ≈ steps × s/step, scaled by cell-count ratio (use a range, not a
   point estimate).
4. Wall-impact check: from `history/half_width` the plume half-width/height
   ratio is ≈ 0.42–0.44 at 300-L0 height for phi0 0.75–5 %; extrapolate
   linearly to the new domain height and flag cases that would hit the side
   wall (60 cm domain ≈ 300 L0 each side at L0=1 mm).
5. Report grid + estimate to the user BEFORE launching (standing request:
   "网格密度在跑之前汇报一下"). Offer two grid options (full res vs fast) with
   wall-clock ranges. Keep source-region resolution ≈ 0.05 L0 (20 cells across
   L0) to match the 20× matrix.

## Running / launching

- MATLAB is on a **local NTFS partition** (`/dev/nvme0n1p4`, label `shareddata`) mounted at
  `/mnt/shareddata`; binary `/mnt/shareddata/softwares/MATLAB/R2026a/bin/matlab`. It is
  **NOT auto-mounted after reboot** and is **not in fstab**. If `/mnt/shareddata` is empty,
  MATLAB is unreachable and every run/probe/A-B fails. I have no passwordless sudo, so the
  USER must run: `sudo mount -t ntfs-3g /dev/nvme0n1p4 /mnt/shareddata`. (Earlier notes
  mislabeled this as a "network share" — it is a local disk partition.)
- Launch: systemd user units `plume20x-{gc,w10}.service`, or ad-hoc
  `matlab -nodisplay -singleCompThread -batch "addpath('server'); <pool>()"`.

## In-place optimization + language-port decision (2026-10-17)

- **Language-port study: COMPLETED** → `PLUME_LANG_REPORT.md` (plume20x-data). Each CN step
  is **3** Cholesky-preconditioned PCG solves (not 2) and the bubble parcels number 4–7× the
  grid cells, so a C/C++/Fortran port is worth only ~1.3–2.5× (NOT 10×); Amdahl cap ~1.67×.
  User chose **in-place MATLAB optimization** (~1–3 days) over porting (12–25 person-days).
- **Optimization implemented** (commit `630b51c`, plume-video-work): DBG per-step `fprintf`
  capped behind a flag (default off), `coupling.m` per-step sparse-matrix rebuild → cached
  triplets + column scaling, `sample.m`/`deposit.m` persistent buffers, dt-aware Helmholtz
  preconditioner **default OFF** (Tier-2). Original engine preserved at
  `engine_backup_pre_opt_20261017/`.
- **A/B + probe harness** in `plume-video-work/server/`: `opt_ab.m` / `opt_ab_run.sh` /
  `opt_compare.m` (exact saved-state compare in separate matlab processes) + `probe_timing.m`.
- **STATUS: A/B + probe NOT yet run (MATLAB not mounted) ⇒ optimization not yet validated.**
  After remount: `bash server/opt_ab_run.sh`, then `probe_timing(3000)`, then launch the
  9-case pool. Do NOT trust Codex's self-report — read the git diff of every numeric-sensitive
  file and confirm bit-exact-by-construction before calling it done.

## Current state (2026-10-17)

9-case matrix: domain 80 cm tall × 60 cm wide, L0 = 1 mm, Ub {1, 3, 8} mm/s ×
phi0 {5, 10, 15} %, 120 s, grid **280×260** (CONFIRMED by user). Specs →
`review/specs_60x80/plume20x_1mm_phi0{05,10,15}_Ub{1e3,3e3,8e3}.json`, driver
`run_60x80_case.m` (half_width 0.30/L0, height 0.80/L0), pool `pool_9_120s.m` (MAXW=8,
retry=3). Codex was building these at handoff — VERIFY (json.tool, .m syntax, git commit
landed) before use. Blocked on the MATLAB remount above. Steps ≈ 214 × t*_end(120 s):
~570k / ~804k / ~984k (5 / 10 / 15 %); 9 parallel → wall-clock ≈ slowest case (~2 weeks).

## See also

- `references/run_environment_and_20x_baseline.md` — machine identity, the
  MATLAB/NTFS-remount root-cause + user command, the 20× W1 baseline table,
  parcel_rate scaling rule, the in-place optimization + A/B harness detail,
  the completed language-port study, and the 60×80 / 120 s matrix state.
