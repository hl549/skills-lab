---
name: external-agent-job-supervision
description: "Use when supervising a long external coding-agent run."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [codex, claude-code, opencode, delegation, supervision, background, git-snapshot]
    related: [codex, claude-code, opencode, delegate_task, report-review]
---

# External Agent Job Supervision

Supervising a LONG external coding-agent run (Codex CLI / claude-code /
opencode) doing structural work — audits, mass refactors, library
restructuring — as opposed to the one-shot feature tasks the vendor
skills (`codex`, `claude-code`) cover. Make each stage verifiable and keep
live state untouched until review. A copied checkout is a review boundary;
actual containment depends on the selected sandbox and credentials.

## When to use

- Delegating a multi-hour / many-file job (100+ files, whole-library
  restructure, cross-cutting audit) to an external CLI agent.
- Any run where the agent writes to a directory you also use live.
- Runs you will want to audit later ("show me what changed and why").

Do NOT use for: one-shot `codex exec "fix X"` tasks (the `codex` skill
covers those), or `delegate_task` subagents (different tool, same
principles apply by analogy).

## Step 1 — Choose containment and snapshot the tracked files

Never let the external agent edit the live tree directly. Choose the sandbox
per risk: read-only for audits; workspace-write for bounded repository edits;
an isolated container/VM with restricted mounts, credentials and network for
untrusted code or broad changes. Verify the installed CLI's effective policy.
A workdir and git snapshot cannot constrain writes outside the checkout.

```bash
JOB_DIR=$(mktemp -d "${TMPDIR:-/tmp}/audit-job.XXXXXX")
cp -r <live_dir> "$JOB_DIR/target"
cd "$JOB_DIR" && git init -q
# copy any input artifacts the job needs (reports, inventories, specs)
git add -A && git -c user.email=j@l -c user.name=job commit -m "baseline"
git rev-parse --short HEAD   # record: this is the rollback point
```

Record the baseline SHA and initial status, including ignored and untracked
paths. **Git rollback covers tracked files only**: compare tracked changes
with `git diff <baseline>`, and inventory untracked/ignored paths separately.
Restoring tracked files does not remove all new files, undo writes outside the
checkout, or reverse network/API/database effects. Do not blanket-clean files;
remove only verified task-created paths, preserving pre-existing work.

Require an **allow-list of expected external writes** before launch, even if
empty: exact outside paths or services, operation, purpose, owner and recovery
plan (for example an explicitly selected cache or result directory). A prompt
allow-list is not enforcement; use sandbox mounts/permissions for enforcement.
Use `danger-full-access` only when the task's risk and authorization support
host-wide access. In that mode require **pre/post snapshots of outside paths**:
inventory the live source tree, each allow-listed location and other identified
at-risk paths before launch and after exit, including untracked files; record
existence, content hashes and relevant metadata, and preserve recoverable copies
where needed. Compare additions, deletions and changes against the allow-list.
These snapshots detect changes only in their recorded scope; they do not prove
that no other host path was touched. Audit external service effects separately;
if their risk cannot be bounded or recovered, use stronger isolation.

## Step 2 — Write a spec FILE, not a one-liner

For structural work the prompt must be a detailed markdown spec
(phases in execution order, per-item deltas, hard constraints,
explicit deliverables). Launch with:

```bash
codex exec --sandbox workspace-write "$(cat exec_spec.md)"
```

Spec template (proven shape):
1. **Goal** — end state in 3-4 bullets.
2. **Standard** — the per-item acceptance bar (e.g. "A-grade = correct,
   complete, reproducible, honest about limitations").
3. **Execution order** — numbered phases; "append to MANIFEST.md as you go".
4. **Deliverables** — the concrete artifacts that make the run auditable:
   a per-item changelog (`MANIFEST.md`), a machine-readable JSON summary,
   and an appended results section in the input report.
5. **Hard constraints** — allowed repository paths, the allow-list of expected
   external writes, selected sandbox and pre/post snapshot locations;
   "do not fabricate verification", "preserve useful content — merge =
   consolidate, not drop". Natural-language constraints do not enforce containment.

Requiring the changelog is what turns a black-box run into a reviewable
one; without it you must re-read every changed file yourself.

## Step 3 — Launch (background + PTY + notification)

```
terminal(command="cd <workdir> && codex exec --sandbox workspace-write \"$(cat exec_spec.md)\" > run.log 2>&1",
         background=true, notify_on_complete=true, timeout=<generous>)
```

- Use a PTY only if the chosen adapter needs interactive terminal behavior;
  `codex exec` supports noninteractive execution.
- `notify_on_complete=true` — it is a bounded task; you get one
  notification at exit and can keep working meanwhile.
- Sandbox startup errors (for example bubblewrap namespace failures) require
  repairing the sandbox or moving to a compatible isolated environment. Do not
  silently fall back to `danger-full-access`. Any selected full-access run must
  meet Step 1's risk, allow-list and outside-snapshot requirements.

## Step 4 — Verify the launch (do NOT trust silence)

After 45-60s, confirm it is actually working and not stuck:

```bash
sleep 60 && tail -8 run.log | cut -c1-200
cd <workdir> && git status --short | head -30
```

Healthy signs: log shows file reads / web searches / planning; `git
status` starts showing new/modified files (or a fresh MANIFEST.md
appears). Stuck signs: log frozen on sandbox setup, no new files after
2-3 minutes, or the process already exited (check `process poll`).

## Step 5 — At completion: review BEFORE anything reaches live state

1. Read the changelog (`MANIFEST.md`) + results section first — that is
   the map.
2. Spot-check the highest-risk changes against their evidence
   (a reviewer-grade pass: `delegate_task` or a second
   `codex exec` round on the same repo re-grading the result).
3. Compare the pre/post tracked, untracked and outside-path inventories; report
   every unexpected write and external effect. Recovery beyond tracked files
   requires its own verified backup or service-specific procedure.
4. Only then copy/apply the accepted result to the live tree — or hand
   the diff to the user for sign-off when the blast radius is large
   (a whole skills library is large; the user picks which groups to apply).

## Pitfalls

- **Live tree edited in place** = the classic failure mode. The snapshot
  copy is what makes "review then apply" possible. Always `cp -r` into
  the job dir, never run the agent with the live dir as cwd.
- **One-line prompts for structural jobs** produce unguided mass
  edits. If the job touches >10 files, write the spec file.
- **Silent launch ≠ healthy launch**: gateway contexts can stall the
  agent in sandbox setup with exit code still pending. The Step-4 check
  exists because a stuck run can sit for an hour while looking fine.
- **The agent's self-report is not verification** — a run that says "done,
  all fixed" may have missed half the items; the changelog + a second
  independent pass are the check.
- **Token/cost is real**: a 117-file audit at high reasoning effort
  cost ~450k tokens. Scope the spec tightly; ask for the report, not
  exploratory prose.
- Keep the input report/data files inside the job repo (append-only to
  them) so the output references are self-contained and reviewable later.
