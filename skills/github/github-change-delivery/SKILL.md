---
name: github-change-delivery
description: Use when delivering GitHub issues, branches or PRs.
version: 2.0.0
metadata:
  aliases:
  - github-issue-to-pr
  - github-pr-workflow
---


# GitHub change delivery

## Shared change, PR and CI core

Preflight repository instructions, clean/dirty state, remote/default branch, base/head SHAs, `git --version`, `gh --version`/auth or the actual connector. Preserve user edits; select a task branch/worktree without resetting unrelated changes. GitHub CLI/service execution is unverified (2026-10-28) on this host; probe command help. Use github-auth for identity/read/write scopes; never scrape secret files or embed tokens in remotes.

1. Define acceptance criteria and changed-file scope against an explicit base. Read surrounding code and tests. Implement the smallest complete fix; inspect related call sites and state whether they share the defect. Prove regression behavior with a pre-fix checkout/fixture, preserving the live working tree; do not temporarily sabotage user work in place.
2. Run appropriate formatter/lint/type/test gates and preserve exit status. Compare failures by identity to the same baseline/environment, not only counts. Independently review the actual complete diff. Stage only intended paths; commit/push/open PR only as authorized by the delivery request.
3. Push the named branch and create the PR with explicit base/head. Save multiline description to a file and use `gh pr create --title TITLE --body-file BODY_FILE`; describe problem/result and tests, linking the issue when appropriate. Read back URL, title/body, head SHA, base and changed files; ambiguous create failures require searching existing PRs before retry.
4. Track checks and statuses for the **current head SHA**, including Actions check-runs and commit statuses; old green results do not verify a new push. Read failure logs, distinguish baseline/infrastructure from introduced failures, and fix within scope. Bound automatic fix cycles (normally three), then report blockers. A missing expected check is pending/incomplete, not green.
5. Merge/auto-merge only within explicit user authorization and repository requirements. Verify merged state and merge SHA; delete branches only within cleanup scope and after successful merge. Issue comments, review requests and messages likewise require authorized communication. Report open/CI-pending/failed/merged/released states separately.

## Variants and triggers

### github-issue-to-pr — “fix issue #N and open a PR”

Read live issue body **and full thread**, then search open/closed PRs by issue number and symptom synonyms. Check recent relevant commits and `git log -p -S SYMBOL` for design intent. Reproduce on current code; stale issue prose is not proof. Establish finite acceptance and prove the new regression test fails on the pre-fix version. Open the PR promptly once local gates pass when that is the requested output, then report real CI state.

### github-pr-workflow — branch/PR lifecycle and existing work

Inspect the existing branch/PR before edits. Support scoped commits, push, draft PRs, review requests, CI repair, comments, close, and authorized merge/auto-merge. [Mechanics](references/github-mechanics.md) maps gh and REST operations; commands must use current repo and branch values, not hard-coded main. Reviewing another author's PR remains github-code-review; issue CRUD and repository admin remain separate skills.
