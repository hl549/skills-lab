---
name: external-coding-agents
description: Use when running Claude Code, Codex or OpenCode workers.
version: 2.0.0
metadata:
  aliases:
  - claude-code
  - codex
  - opencode
---


# External coding agents

## Shared isolation, execution and acceptance core

Preflight the chosen binary's resolved path, `--version`, top-level and subcommand `--help`, account/auth and repository instructions. Pin that exact installed version in task metadata; do not silently install `@latest`. Canonical local help was checked 2026-10-28: Codex 0.163.0 and Claude Code 2.1.167. OpenCode is absent; its adapter is documentation-checked but runtime **unverified (2026-10-28)**. Model execution/auth was not exercised for any vendor.

1. Write a task brief with repository/base SHA, allowed files, acceptance checks, output/report format and authorization for commit/push/PR if any. Choose a separate worktree for concurrent or risky changes; retain existing user work. A review-only task gets read-only scope. Check out the actual PR branch before reviewing a cloned repository.
2. Use a noninteractive one-shot mode for bounded jobs; use a PTY for a genuine interactive TUI. A PTY is not required for every vendor's batch mode. Launch in an explicit working directory with captured stdout/stderr, session ID and a bounded timeout. Never accept a trust/permission dialog by blindly sending keys or disable sandboxing to evade a restriction.
3. Poll the actual process/session; distinguish startup failure, blocked permission, progress, timeout and completion. Send follow-up to the same session only when the installed adapter supports it. For Claude, distinguish [same-session resume from a fork with a new ID](references/claude-adapter.md#session-resume-and-fork); record which history branch receives the follow-up. Stop only the task-owned process/session, preserving logs/checkpoints and worktree. Detect duplicate workers before restart.
4. Independently inspect diff, untracked files, acceptance tests and build artifacts. Preserve test exit status. A worker's success text, claimed commit or visual pass is not proof. Read actual commit/PR state if requested; render visual outputs through artifact-review. Resume/repair only the unresolved scope.
5. Report final paths/revisions, checks run and failures/limitations. Parallel workers require explicit task ownership and isolated working trees; integrate serially and recheck interactions.

## Vendor variants and triggers

- **claude-code / Claude Code** — `claude -p` for print automation, interactive `claude` for a TUI. Structured JSON/stream output, resume, project context, agents, hooks and MCP details live in [Claude adapter](references/claude-adapter.md). Command hooks read event JSON from **stdin**, not invented tool-input environment variables.
- **codex / Codex** — `codex exec` is noninteractive; stdin `-`, JSONL output and explicit final-message output are supported in the checked version. Sandbox controls filesystem policy separately from approval policy. Git-repo checking can be explicitly skipped in the supported mode; no blanket “must always init git” rule. See [Codex adapter](references/codex-adapter.md).
- **opencode / OpenCode** — `opencode run` is one-shot; bare `opencode` starts the TUI. Probe binary/PATH resolution before use and select the actual provider/model identifier. See [OpenCode adapter](references/opencode-adapter.md) for resume, structured output and task lifecycle.
