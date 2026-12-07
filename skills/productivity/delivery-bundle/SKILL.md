---
name: delivery-bundle
description: Use when bundling or transferring finished outputs.
version: 1.0.0
metadata:
  aliases:
  - transfer-bundle
  - media-hub
---

# Delivery bundle

Assemble completed outputs (simulation videos/figures, decks, reports) into
ONE directory the user can scp to their own computer. Standing user rule:
transfer finished products only; raw data (grids, parcel records,
intermediates) stays on the local machine and is invoked when needed.

## When to use
- User asks to collect/transfer completed videos or figures to their own PC
- Completed runs are scattered across run dirs and no single transfer point
- Preparing a large output set for scp/rsync (give them a fast-first path)

## Workflow
1. **Inventory first**: `find -type f` by extension + `du -sh` per project
   dir; determine which runs are actually COMPLETE via their official
   validation status (e.g. `video_validation.json` `status` field), not
   file presence alone.
2. **Build the hub** (e.g. `~/media_hub/`) with subdirs per project/topic.
3. **Reuse existing delivery packages** (a prior `delivery/` with
   videos/figures/results/configs): rsync it as-is — do not rebuild what
   is already packaged.
4. **Large media on the same filesystem: hard-link, don't copy** —
   `ln <src> <hub>/<name>/`; verify with `stat -c %i` (identical inodes,
   zero extra disk, deleting the hub never touches originals).
   Cross-device → plain cp.
5. **Accompany each run with its validation artifacts** (validation json,
   metadata, keyframe PNGs, poster) so the bundle is self-documenting.
6. **Write README.md**: per-subdir contents with expected counts, validation
   status with the actual numbers (which gate each passed), exact scp
   commands (fast small finished layer first, full bundle second), and the
   top-up procedure for runs that finish later.
7. **Verify**: per-type file counts vs expected (mp4/avi/png/mat/csv/json);
   every validation JSON's status field; `file` probe on one large media
   to confirm it is not truncated.
8. **Report**: total + per-subdir sizes, verification results, recommended
   transfer order.

## Pitfalls
- **Your threshold ≠ the official gate.** Do not judge validation reports
  with your own ad-hoc numeric threshold (e.g. flagging div=1.006e-9 as
  "BAD" at a 1e-9 cut). Read the generating script for the actual asserted
  gates (e.g. verify_run_video.m: divergence < 1e-7, gas budget < 1e-9);
  `status: passed` from that script is the source of truth. If an ad-hoc
  check flags a row, check which gate applies before reporting a failure.
- **In-progress runs**: exclude them and name the gap in the README (e.g.
  8/9 runs, 9th still running) plus the exact top-up steps for when it
  finishes.
- **Snapshot drift**: new outputs appear between inventory and bundling —
  re-count before declaring parity.
- **State raw-data exclusion explicitly** in the README (what stays at
  which original path), per the user's standing rule.
- `rsync -a --ignore-existing` copies new files but never overwrites — use
  plain `rsync -a` for the update pass.

## Verification
- Per-type counts == README's expected counts (1:1)
- Hard links verified by inode equality for every large media
- Every validation JSON: `status: passed` (or the documented exception)
- README scp paths exist; hub total size reported
