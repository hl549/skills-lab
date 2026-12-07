# Historical reference status

Unverified (2026-10-28): inherited project observations, not current host/run state. Reconcile dates, commits and logs before relying on results or paths.

# Run environment + optimization + 60×80 matrix (session detail, 2026-10-17)

## Machine identity (verified)
- `100.126.83.95` = this machine's Tailscale IP (`tailscale ip -4` returns it; `hostname -I` also lists it). Old session notes called it a "remote server" — WRONG. It is the local box; no VM/container (no docker/podman/libvirt).
- Box: `haihanli-3XS-EDGE-FE-INTEL` (ASUS Z790), Intel Core Ultra 7 270K Plus, 24 cores, 122 GB RAM, RTX 5090 32 GB. All s/step baselines below were measured on this machine.

## Where MATLAB lives (ROOT CAUSE of "MATLAB missing")
- MATLAB is on a **local NTFS partition, NOT a network share**: `/dev/nvme0n1p4` (976 GB, label `shareddata`, on the WD_BLACK 2 TB `nvme0n1`). Mount point `/mnt/shareddata`; binary `/mnt/shareddata/softwares/MATLAB/R2026a/bin/matlab`. Verified via `udisksctl status` + `lsblk`; smbclient probes found NO SMB host, so the earlier "network share" theory was wrong.
- It does **NOT auto-mount after reboot** and is **not in fstab**. After a reboot `/mnt/shareddata` is an empty dir → MATLAB is unreachable and every run / probe / A-B fails.
- I have **no passwordless sudo** (`sudo -n true` → "interactive authentication is required"; device is `root:disk 660`, user not in `disk`). `udisksctl mount -b /dev/nvme0n1p4` needs polkit auth (headless → no); `ntfs-3g` needs device access (root) → no.
- **Fix (the USER must run):** `sudo mount -t ntfs-3g /dev/nvme0n1p4 /mnt/shareddata`
- Re-confirm: `ls /mnt/shareddata/softwares/MATLAB/R2026a/bin/matlab`. Re-locate if the path changed: `ls ~/matlab_crash_dump.* ~/.matlab/`; `grep -a "MATLAB Root" ~/matlab_crash_dump.*`; `grep -rn "matlabBin\|softwares/MATLAB" */server/ ~/.config/systemd/user/`.
- Launch units: `~/.config/systemd/user/plume20x-{gc,w10}.service`, `WorkingDirectory=/home/haihanli/plume-video-work`, `MATLAB_PREFDIR=.../plume-video-work/.runtime`, `ExecStart=/mnt/shareddata/.../matlab -nodisplay -singleCompThread -batch "addpath('server'); matrix_pool()"`, `Restart=on-failure`, logs → `~/plume-video-work/pool20x_{gc,w10}.log`.
- Historical pool wall-clock evidence: `~/plume-video-work/pool20x_w10.log` ends `POOL ALL DONE at 1469.8 min (OK=10 FAILED=10)` (W10 fine-grid pool, 20 parallel).

## 20× W1-column baseline (read from result.mat via h5py)
L0 = 1 mm, grid 220×200, half-width 100 L0, height 300 L0, observation 60 s, Ub = 6 mm/s:

| case | phi0 | steps | elapsed | s/step |
|---|---|---|---|---|
| W1_M0p3 | 0.75 % | ~110k | ~2.2 d | 1.74 |
| W1_M1p0 | 2.5 % | ~202k | ~2.9 d | 1.24 |
| W1_M2p0 | 5 % | ~283k | ~3.2 d | 0.99 |

- dt identical across cases → CFL-limited (214 steps/t*), independent of domain size. s/step DROPS as phi0 rises (fewer pressure iterations at higher phi0) — use the right column's s/step when extrapolating.
- h5py shape gotcha (still bites): `history/*` arrays are (ny, nsamp) → reduce `axis=1`; `grid/yc` is (1, ny+1) → `.ravel()` before boolean indexing (masks otherwise raise IndexError).

## parcel_rate scaling (for building new specs)
- At fixed phi0, `parcel_rate ∝ Ub`: e.g. phi0 = 5 % → 452 @ Ub = 3e-4 m/s, 904 @ Ub = 6e-3 m/s (exactly 2×). Decreases super-linearly with phi0 (keeps the active-parcel population bounded ~1e5–3e5; historical median ~2.3e5 for W1_M1p0).
- For a new spec: take the existing anchor spec with the closest phi0 and nearest Ub, scale `parcel_rate` by (Ub_new / Ub_anchor), and record the basis. Do NOT invent a value.

## In-place optimization (commit 630b51c, plume-video-work) — DONE, tests PENDING
Decision: optimize MATLAB **in place** (NOT a language port). Original engine preserved + backed up at `engine_backup_pre_opt_20261017/` (24 .m, byte-identical); the A/B "old" side uses the backup.
- **Tier-1 (default; bit-exact BY CONSTRUCTION — confirmed by reading the diffs):**
  - DBG per-step `fprintf` (fired whenever dt < 0.02 ≈ 75 %+ of steps) now capped behind `output.debug_step_log` (default off) — the #1 suspect.
  - `coupling.m`: per-step rebuild of the n×n sparse matrix → pre-cached `-C` CSC triplets + column scaling (same per-element multiply order ⇒ bit-identical).
  - `sample.m`: persistent grid buffers; never-written boundary cells stay the zero they were allocated with ⇒ matches the old fresh-zeros.
  - `deposit.m`: drops redundant masks + reuses `g.zero_alpha` (MATLAB copy-on-write ⇒ no cache pollution on the empty-particle path).
  - `ages` fast-path: when inject adds no particles, `birth` is all `-inf` ⇒ old `min(dt,inf)=dt` ≡ new `ages=dt`.
  - Dropped `ph.vx/ph.vy` (downstream uses only x/y).
- **Tier-2 (default OFF, flag `numerics.helmholtz_factor_dt_aware`):** dt-aware Helmholtz Cholesky preconditioner (the old one used a dt_max reference; actual dt is ~8.6× smaller → more iterations, maxH up to 155). The A/B compare asserts Tier-2 is OFF.
- **A/B + probe harness (server/):** `opt_ab.m` (deterministic smoke-CN; old via backup engine, new via engine; SEPARATE matlab processes + a `which('plume.run')` assert to stop package-cache crossover), `opt_ab_run.sh` (isolated processes + missing-binary guard → exit 127), `opt_compare.m` (exact saved state: steps, final.q/alpha, particles x/y/weight, history, result-minus-elapsed, 3 snapshots, checkpoint; NaN bits via `opt_assert_equal.m`), `opt_checks.m`, `opt_curve_compare.m` (Tier-2 curve tolerance), `probe_timing.m` (N-step perf probe, default 3000, reports mean s/step).
- **Status: A/B + probe NOT yet run (MATLAB not mounted) ⇒ the optimization is NOT yet validated by tests.** After the remount: `bash server/opt_ab_run.sh`, then `probe_timing(3000)`; only then start the 9-case pool.
- **Verification pattern (do NOT trust Codex's self-report):** read the git diff of EVERY numeric-sensitive file (coupling / sample / deposit / inject / run / grid / cn_step); confirm each change is bit-exact **by construction** (not "should be"); confirm Tier-2 is behind a flag and OFF by default; confirm the A/B compares exact saved state in separate processes.

## Language-port study — COMPLETED (PLUME_LANG_REPORT.md in plume20x-data)
- Codex study done; the report traces numbers to result.mat where possible and explicitly says where per-step PCG counts are NOT stored (instead of estimating).
- Corrections to my preliminary notes: each CN step is **3** PCG solves (rhs→project, cn_step, final project), not 2; bubble parcels are 4–7× the grid cell count (median ~2.3e5). So a C/C++/Fortran port is worth ~**1.3–2.5×** (NOT 10×); Amdahl cap ~1.67× even if solves were free (bottleneck is parcel sampling/deposit + iteration count, not the interpreter). Python ≈ 0.7–1.2× (don't port to it).
- User chose in-place optimization (cheaper: ~1–3 days) over porting (12–25 person-days). Target: MATLAB 1.2–1.6× from Tier-1 (DBG cap + coupling assembly + buffer reuse); Tier-2 (dt-aware preconditioner) on top if A/B passes.
- PITFALL (hit this session): launching `codex exec` with a prompt containing double quotes (e.g. "PCG") breaks bash with `unexpected EOF while looking for matching '"'`. Fix: write the full `codex exec ...` line into a `.sh` launcher (prompt in single quotes) and run `bash launcher.sh` with `background=true`.

## 60×80 / 120 s matrix — current state (2026-10-17)
- CONFIRMED params: domain 80 cm tall × 60 cm wide, L0 = 1 mm, Ub {1,3,8} mm/s × phi0 {5,10,15} %, 120 s, grid **280×260**.
- 280×260 feasibility (checked against grid.m assertions): x = 20 source cells (0.05 L0) + 130 outer/side stretched to ~4.56 L0 (last ≥ h ✓); y = 20 rows @0.05 L0 + 240 stretched to ~6.6 L0 (✓); 72.8k cells (1.65× baseline).
- Driver `run_60x80_case.m` = copy of `run_20x_case.m` with `c.grid.half_width = 0.30/L0` (60 cm total, symmetric) and `c.grid.height = 0.80/L0` (80 cm). Pool `pool_9_120s.m` = `pool_slip9.m` template (MAXW=8, MAX_RETRY=3, fast-first order). Specs → `review/specs_60x80/plume20x_1mm_phi0{05,10,15}_Ub{1e3,3e3,8e3}.json`; output dir `/mnt/shareddata/research/bubble_plume/runs60x80/<case>`.
- Steps ≈ 214 × t*_end(120 s): 5 % → 2657 (~570k), 10 % → 3758 (~804k), 15 % → 4603 (~984k). Ub does not change step count.
- Wall-impact (physical, real 60 cm vessel): at 800 L0 height the 10/15 % plumes reach ~340–370 L0 half-width > 300 L0 half-domain → they hit the side wall; 5 % ≈ 180–200 L0, clear.
- **Specs/driver/pool were being built by Codex at handoff — VERIFY before use:** the 9 JSONs must parse (`json.tool`), the 3 .m files must be valid MATLAB (balanced function/if/for/end), and the git commit must have landed. Do NOT trust the completion report.

## t*_end / step-count quick reference
- `t*_end = observation_s / tp`, `tp = sqrt(L0/(phi0*g))` (depends only on phi0, not Ub).
- 60 s: 5 % → 1328, 10 % → 1878, 15 % → 2300.  120 s: 2657 / 3758 / 4603.
