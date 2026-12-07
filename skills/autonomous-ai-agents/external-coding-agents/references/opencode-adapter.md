# OpenCode adapter

[Official CLI](https://opencode.ai/docs/cli/) checked 2026-10-28. Binary absent here: runtime/version unverified (2026-10-28). Before activation resolve `command -v opencode`, record/pin its exact version, and inspect `opencode run --help`, `opencode session --help`, provider/auth and model discovery. Do not install an unpinned latest package.

`opencode run "Read task-brief.md and perform only its scope"` is the documented one-shot path; bare `opencode` is the TUI and needs interactive terminal support. JSON-format/file attachment/model flags, continue/session IDs, export/import, stats/cost and server attach are separate options; select only flags shown by the installed help. `-c` continues the last session, `-s ID` selects a session in the documented TUI; verify placement for run mode.

For a PR, use the configured GitHub adapter or `gh pr checkout N` in an isolated clone before review, then check head/base/diff. Scope file attachments to relevant complete files; do not silently truncate the diff to the first 20 paths. Retain session logs, cancellation/timeout state and one owner per worktree. Success requires a produced diff/artifact and independent acceptance checks, not merely a TUI exit.
