# Codex adapter

Local contract: `codex-cli 0.163.0`, `codex exec --help`, checked 2026-10-28. [Official noninteractive mode](https://learn.chatgpt.com/docs/non-interactive-mode) checked the same date. No model job/auth test was run.

```bash
codex exec --sandbox workspace-write --json --output-last-message result.txt - < task-brief.txt
```

Run in the task worktree or pass `-C WORKDIR`. Use `read-only` for reviews. `workspace-write` selects a sandbox; it is not a promise to approve every operation. If the sandbox fails, diagnose the installation or use the supported authorized environment; do not automatically switch to full access. Noninteractive exec accepts pipes without PTY. `--skip-git-repo-check` permits intentional non-repo tasks in this version. `--output-schema FILE` constrains final output; JSONL events are distinct from the final response.

Use `codex exec resume --help` for exact session-resume arguments; retain an explicit session ID rather than blindly resuming the latest concurrent job. `codex exec review --help` supplies review modes. For PR review, fetch/check out the actual PR head and verify its SHA before launching. A cloned default branch is not that PR. External worktrees and batch PR tasks share the umbrella's isolation and independent diff/test checks. A commit/push is only appropriate when authorized in the task brief.
