# Claude Code adapter

Checked local `claude --version` / `--help`: 2.1.167 on 2026-10-28. [CLI](https://code.claude.com/docs/en/cli-reference) and [hooks](https://code.claude.com/docs/en/hooks) contracts checked the same date. Authenticated execution unverified (2026-10-28).

From an explicit trusted worktree: `claude -p "Read task-brief.md and perform only its scope" --output-format json`. Capture process status and JSON result/error; do not infer success from a partial stream. Streaming uses `--output-format stream-json --verbose`; bidirectional mode additionally requires the installed `--input-format stream-json` protocol, not raw text writes. Piped file content is supported. `--json-schema` can constrain final structured output, but validate schema/coverage yourself. Budget/turn limits, fallback model and optional `--bare` must be confirmed against this binary's help; bare mode changes context/auth discovery.

## Session resume and fork

Resume the same history and session ID with `--resume "$SESSION_ID"`. To branch from that history with a **new session ID**, add `--fork-session`; subsequent follow-ups must use the returned fork ID, not the parent ID. Recover the parent ID from the saved JSON result (or session listing), then run from the trusted task worktree:

```bash
# Continue the existing session.
claude -p "Continue the agreed task" --resume "$SESSION_ID" --output-format json > resumed.json
# Or explore an independent branch from its history.
claude -p "Try the alternate approach within the task scope" --resume "$SESSION_ID" --fork-session --output-format json > forked.json
FORK_ID=$(python3 -c 'import json; print(json.load(open("forked.json"))["session_id"])')
test -n "$FORK_ID" && test "$FORK_ID" != "$SESSION_ID" || exit 1
# Continue the fork only after checking its result/error and process status.
claude -p "Continue the alternate approach" --resume "$FORK_ID" --output-format json
```

Choose one route; running both examples sequentially first extends the parent history. Record parent/fork IDs and confirm the returned JSON `session_id` stays the same for ordinary resume and differs for a fork. A conversation fork does not isolate filesystem changes; use the worktree policy from the shared core. See the official [Claude CLI reference](https://code.claude.com/docs/en/cli-reference) for `--resume`, `--continue` and `--fork-session`. Authenticated session creation remains unverified here.

Interactive sessions need a real terminal; tmux is optional if it helps capture panes, not a product requirement. Read dialogs/status before responding. Resume the explicit session with `--resume ID`; `--continue` chooses the latest session in the current directory and can be ambiguous when workers share it. Record the session ID, context/compaction state and cost. Do not automate blind acceptance of bypass-permission dialogs.

Project context: use CLAUDE.md and the installed rules/skills layout; project/user/managed settings and permission rules may differ by installation. Inspect effective settings before changing them. Custom subagents and `--agents` are vendor-specific configuration, not permission to spawn workers in an unrelated task. MCP discovery/config scope and tool names come from `claude mcp --help` and the actual server; pin packages before installation and avoid copied guessed MCP package names. Keep task prompts bounded and include acceptance criteria to manage cost.

Command hooks receive event JSON on stdin, including `hook_event_name`, `tool_name` and event-specific `tool_input`. Use `scripts/claude_hook.py` as a read-only PostToolUse Python lint example. Configure its absolute path with an Edit|Write matcher in the installed hook schema. It does not autofix or serve as a security filter. Parse the actual event and allow only in-project Python files; malformed data exits nonzero. Hook event types/exit effects vary; verify the selected event contract instead of claiming a fixed list of eight. Never use regex command matching as a complete shell-security policy.
