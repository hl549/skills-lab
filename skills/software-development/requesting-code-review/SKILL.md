---
name: requesting-code-review
description: Use when reviewing changes before delivery.
version: 2.0.0
---


# Review an explicit change set

Triggers: pre-commit verification, review before merge, verify my changes, security scan, quality gate.

## Shared review contract

1. Record acceptance criteria and choose one scope: committed BASE..HEAD, staged snapshot, or named working-tree files against BASE. Record base/head object IDs, file list and patch SHA256. Include staged and unstaged portions intentionally; never silently switch from an empty staged diff to the last commit. Read surrounding code and relevant configuration.
2. Discover the repository's documented build/test/lint commands and locked tool versions. Run checks relevant to changed behavior, then required repository checks. Preserve the actual exit code: redirect command output to a log, save `$?`, and only then display a tail. With pipelines enable `set -o pipefail`; do not make a failed test succeed by piping it to tail.
3. If a baseline is needed, create an isolated detached worktree at BASE with equivalent dependencies and inputs. Do not stash user work to run it. Compare failing test IDs, assertion/error signatures and relevant environment, not only failure counts. Existing failures remain reported; new failures and changed failure behavior need investigation.
4. Scan for exposed secrets (redact values in reports), shell/SQL injection, unsafe deserialization/eval, auth boundaries and data loss. Pattern matches are leads, not findings without reachable context. Review concurrency, resource cleanup, error handling, public API compatibility, observability and missing behavioral coverage.
5. Report findings with severity, file/line, concrete trigger, impact, evidence and suggested repair. Include checks skipped/failed and scope limitations. An independent reviewer is useful when requested/available; provide the exact scope and acceptance criteria. Self-review remains useful and must be identified honestly.
6. Report-only review ends with the report. If repairs are authorized, make targeted changes, update the scope hash and rerun affected/required checks. Bound review/repair to two cycles before surfacing unresolved issues. Committing/pushing follows the user's delivery scope, not automatic review completion. Stage only the intended file/hunk set, inspect `git diff --cached`, then verify any requested commit's tree and remote result.

## Verification record

Store scope IDs/hash, files, command/version/exit status, baseline/current failure identities and findings. Re-read this record against the final diff; stale results do not certify later edits. No changes or no installed test runner is a reported state, not an automatic pass. Documentation and configuration changes receive proportionate content/schema checks rather than a universal exemption.
