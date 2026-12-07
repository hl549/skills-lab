> Historical adapter reference; unverified (2026-10-28) against the current Hermes version. Parameterize identities and use supported authorized configuration paths. SKILL.md governs.

# 2026-08-24 ops notes (QQ pairing + Weixin rate-limit round 2)

## QQ Bot (qqbot) pairing — validated
- Unknown first-time DMer gets a pairing code from the bot; codes expire (~1 h). Approving a stale one fails with "not found or expired" — just have them message again for a fresh code. Approve: `hermes pairing approve qqbot <code>`; verified state lands in `~/.hermes/platforms/pairing/qqbot-approved.json`.
- Sessions land in state.db as `source='qqbot'` with user_id = 32-hex id (no @domain suffix). No local credential/session dir needed (unlike WhatsApp Baileys) — nothing to re-login, pairing is permanent.

## Weixin rate-limit round 2: post-(-2) retry loop still dropped messages
The 8/18 wait-out patch only covered PRE-send. Real failure path: after a live `-2`, the retry loop slept just **3 s** between attempts while iLink's server-side cooldown is ~30–60 s → all retries burned in ~9 s, chunk dropped (journal evidence 18:20–18:27: every send failing for ~7 min).

Fixed behavior (same `_send_text_chunk`; env `WEIXIN_RATE_LIMIT_MAX_WAIT_SECONDS`, default 600):
- On `-2` → wait out the FULL remaining cooldown (+15% buffer), then resend the IDENTICAL chunk; loop until success.
- ≥4 consecutive rate-limit events escalate the window (~90 s, env-tunable base).
- Give up only when the per-chunk wait budget exhausts → ERROR log, never a silent drop.

Test pattern that made this verifiable (`tests/gateway/test_weixin.py`, 31 pass):
- **FakeClock**: mock `asyncio.sleep` with a side_effect that advances a virtual clock variable — deterministic test of wait-out + resend without real sleeping.
- **AsyncMock off-by-one**: `await_count` increments BEFORE side_effect runs → a lambda condition like `if mock.await_count < 2` is shifted by one (attempts 1,2 fail / attempt 3 succeeds needs `< 2`, not `< 3`).

## Deployment gotcha (verified live)
If gateway restart is policy-blocked, do not use a signal/cron/tool detour. Prepare the configuration change and use the supported authorized operator route; read back effective version and startup timestamp afterward.
