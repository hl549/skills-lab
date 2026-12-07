> Historical adapter reference; unverified (2026-10-28) against the current Hermes version. Parameterize identities and use supported authorized configuration paths. SKILL.md governs.

# Weixin channel skipped after multiplex reload — token pre-check (2026-09-07 incident, fixed no-rescan)

## Symptom signature
- After a multiplex/multiprofile gateway reload or restart: weixin channel dark for hours; no weixin inbound reaches the DB; **zero poll errors in the log** (the adapter was never started, so there's nothing failing — it's just absent).
- `~/.hermes/logs/gateway.log` shows (repeated at each reload):
  - `INFO gateway.run: Skipping weixin on default profile: no bot credential in this profile's secrets. Secondary multiplexed profiles that provide the token will still connect.`
  - `WARNING gateway.run: weixin is enabled but no profile (default or secondary) provided a bot credential for it — the platform is not being served. Add its token to the profile that should own it, or disable the platform.`
- Confirm: `grep -a "bot credential" ~/.hermes/logs/gateway.log` + `grep -c "^WEIXIN_TOKEN=" ~/.hermes/.env` + mtime of `~/.hermes/weixin/accounts/`.

## Root cause
Per-profile credential pre-check runs **before adapters are created** and only sees profile secrets (`platform_config.token`). The iLink token is persisted in `~/.hermes/weixin/accounts/<bot>.json` (`token` key, 58 chars) and the adapter has a runtime fallback that reads it — but the pre-check doesn't know about that fallback. When `gateway.multiplex_profiles` is on and `.env` has `WEIXIN_ACCOUNT_ID` but no `WEIXIN_TOKEN`, every reload skips the whole platform. Triggered here at 01:45 and 11:21 (2026-09-07); channel dark ~10h.

## Fix (no re-scan needed)
1. `cp ~/.hermes/.env /tmp/env.bak-$(date +%s)`
2. Append the persisted token to `~/.hermes/.env` as `WEIXIN_TOKEN=***
   - If a configuration file is write-protected, stop that mutation and use the supported authorized operator configuration route. Do not bypass it through another tool.
3. Graceful reload: `kill -USR1 $(cat ~/.hermes/gateway.pid)` (the gateway-hosted-turn-safe path; systemd Restart=always brings it back with fresh env within ~5s). `systemctl --user reload` exits 0 but no in-place reload was verifiable on this host — don't rely on it.
4. Verify end-to-end: user test-DM arrives via weixin; `journalctl --user -u hermes-gateway | grep -i weixin` shows the poll loop and no new "no bot credential" line.

## Notes
- After the fix, future multiplex reloads find the token in profile secrets (.env loads with override=True and wins over systemd env) — pre-check passes.
- If weixin stops serving again: check token expiry / session expiry (`errcode=-14` → 10-min pause, re-scan) BEFORE suspecting the pre-check a second time.
- Do not confuse with the outbound-only egress failure (inbound still flows, multiple platforms to one vendor die together) — that's `references/gateway-network-egress-outage.md`.
