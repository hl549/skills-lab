---
name: bubble-plume-sim
description: Use when running or estimating bubble-plume simulations.
version: 2.0.0
---


# Bubble-plume simulation

This is the custom MATLAB plume20x engine, not OpenFOAM. Preflight an explicitly supplied project checkout, MATLAB version/license/binary, mounted storage, case specs, data README and available disk/RAM. Resolve all scripts from that selected repository; external engine code is not bundled here, and unavailable code means this optional project workflow cannot run. Do not mount disks or launch pools based on old host assumptions.

1. Read the actual `engine/+plume/` scales/config/grid/run code and active driver. Distinguish the live run checkout from a data/report checkout; record repository SHA, driver path, engine `which` result and output directory in a new dated project-state file. Retain user preference to report grid density and runtime range before a large launch.
2. Check case units and shapes: `Up=sqrt(phi0*g*L0)`, `tp=L0/Up` for this model, physical velocity = dimensionless × Up, length × L0 and time × tp. Verify the actual revision implements these formulas. For MAT v7.3 use a pinned h5py environment, inspect keys/shapes before loading: historical history arrays are `(ny,nsamp)`, scalar `(1,1)`, `yc` may need flattening. Earlier MAT formats require a compatible reader.
3. Validate source-cell resolution, stretched outer grid, source width, parcel rate, observation/sample/snapshot/checkpoint times and wall proximity. A historical half-width/height ratio is a case-specific observation, not a law to extrapolate blindly.
4. Follow numerical-engine-inplace-opt for old/new isolated A/B and production-grid timing. Read per-case recent `Δt*/Δsteps` and seconds/step from a representative probe, include startup/output/parallel contention, and report uncertainty. Do not reuse the old 214 steps/t* across grids or assume Ub has no effect on CFL timestep. The slowest resource-constrained case controls a parallel pool estimate.
5. Launch only the requested case/pool with finite budgets and task-owned logs/checkpoints. Read back actual process identity, selected config, output path and progress; on restart detect existing workers and valid checkpoints before spawning another. Validate saved states/history/snapshots and resulting units before plots/reports.

Status reconciliation: the inherited 2026-10-17 “A/B not run, ~two weeks” note conflicts with the later “A/B verified, ~2.5 days” note. **Neither is certified current**. [Project history](references/project-history.md) and [run-environment baseline](references/run_environment_and_20x_baseline.md) preserve details as dated leads. Current validation/runtime is unverified (2026-10-28); populate project-state with logs/commit/date before claiming either outcome.
