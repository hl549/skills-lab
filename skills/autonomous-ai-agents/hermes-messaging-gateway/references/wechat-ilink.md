> Historical adapter reference; unverified (2026-10-28) against the current Hermes version. Parameterize identities and use supported authorized configuration paths. SKILL.md governs.

# WeChat / iLink (Weixin) — condensed field notes

Source: `~/.hermes/hermes-agent/website/docs/user-guide/messaging/weixin.md` (+ zh-Hans translation under `website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/...`) and live v0.20.x behavior observed 2026-08 on this host. Read the local checkout, not the doc site.

## Identity model
- QR login binds Hermes to an **iLink bot identity** (`<user_id>@im.bot`), a SEPARATE WeChat contact from the account that scanned. `@`-mentioning the personal account in a group is NOT mentioning the bot.
- Bot cannot join ordinary groups and iLink typically does not deliver group events for `...@im.bot` accounts → **DMs only** in practice. `WEIXIN_GROUP_POLICY=open/allowlist` may do nothing (gateway logs a WARNING at startup if set).

## Files & env (`.env`)
| Item | Value / note |
|---|---|
| Credentials file | `~/.hermes/weixin/accounts/<user_id>@im.bot.json` → keys: `token`, `base_url`, `user_id`, `saved_at` |
| Context tokens | `~/.hermes/weixin/accounts/<account>.context-tokens.json` (per-peer, disk-backed) |
| `WEIXIN_ACCOUNT_ID` | REQUIRED — the account file prefix (`<user_id>@im.bot`). Set manually when driving `qr_login()` directly; wizard does it. |
| `WEIXIN_TOKEN` | auto-saved from QR login; only override for manual setups |
| `WEIXIN_BASE_URL` / `WEIXIN_CDN_BASE_URL` | default `https://ilinkai.weixin.qq.com` / `https://novac2c.cdn.weixin.qq.com/c2c` |
| `WEIXIN_DM_POLICY` | docs say default `open`; **observed v0.20.x: pairing enforced at startup** ("No env user allowlists configured ... will deny unknown senders") — approve new DMers via `hermes pairing approve weixin <code>` |
| `WEIXIN_ALLOWED_USERS` | inbound filter for `dm_policy=allowlist`, NOT an invitation system |
| `WEIXIN_GROUP_POLICY` / `_GROUP_ALLOWED_USERS` | group IDs (not member IDs) — usually moot, see above |
| `WEIXIN_HOME_CHANNEL` (+`_NAME`) | cron/notification delivery channel |

## Transport behavior
- Long-poll `getupdates`, 35 s hold; no public endpoint/webhook needed. Sync cursor persisted (`get_updates_buf`).
- Retries: transient err → +2 s (1st–2nd); 3+ repeats → 30 s backoff then reset counter; timeout → immediate re-poll (normal).
- `errcode=-14` session expired → **10-min pause, user must re-scan QR**. Expect this over months of use.
- Dedup: 5-min sliding window on message IDs.
- Token lock: ONE gateway instance per token — kill stray pollers before starting the service or startup fails with "Another local Hermes gateway is already using this Weixin token".

## Media & messaging limits
- Inbound: images (→JPEG), video (→MP4), files, voice (transcription text if present, else SILK audio). All AES-128-ECB encrypted on the CDN; adapter handles transparently (needs `cryptography`).
- Outbound: `send` (Markdown preserved natively), `send_image(_file)`, `send_document`, `send_video` via encrypted CDN upload.
- Max 4000 chars/message; oversized splits at paragraph/fence boundaries, 0.3 s between chunks. Typing indicator while agent works (`typing_ticket` cached 10 min).

## Pairing CLI (validated)
```bash
hermes pairing list                    # pending + approved users per platform
hermes pairing approve weixin <code>   # code shown in 'pairing list' or DM'd to the user
```
Approved users persist — one approval per person, ever.

## Troubleshooting rows (from docs, still accurate)
| Symptom | Fix |
|---|---|
| `aiohttp and cryptography are required` | install into Hermes venv: `cd ~/.hermes/hermes-agent && ./venv/bin/pip install aiohttp cryptography` |
| `WEIXIN_TOKEN is required` / `WEIXIN_ACCOUNT_ID is required` | re-run QR login, or set vars in `.env` |
| Token-in-use error | kill other gateway/stray poller instances |
| No reply to DMs | check policy: allowlist membership or pending pairing code |
| Group silence with no raw events in log | iLink-side limitation — not fixable; use QQ Bot if groups needed |
| QR keeps expiring during scan | auto-refreshes 3× max; hand user fresh capture immediately (see SKILL.md) |
| Terminal QR unreadable | send the liteapp URL or PNG instead of ASCII art |
