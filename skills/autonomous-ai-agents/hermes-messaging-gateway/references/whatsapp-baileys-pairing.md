> Historical adapter reference; unverified (2026-10-28) against the current Hermes version. Parameterize identities and use supported authorized configuration paths. SKILL.md governs.

# WhatsApp (Baileys) pairing — host notes (2026-08, in progress)

Bot mode: a dedicated new number (not the user's own), e.g. CONFIGURED_BOT_PHONE.
Pairing-code flow (no QR camera needed on this headless box).

## Verified facts (observed on this host, Baileys 7.0.0-rc14)

1. **NEVER pass `version` from `fetchLatestBaileysVersion()`.** It pulls GitHub
   master and returned a garbage tuple `[2, 3000, 1043857760]`; the WA server
   rejects the handshake ~300 ms in (no QR ever emitted; raw WS close code **405**
   via `getCodeFromWSError()` — that is a socket close code, NOT a Baileys
   DisconnectReason enum value). Omitting `version` and using the library's
   built-in default: handshake completes, QR event fires, connection held stable.
   The official `bridge.js` in this checkout ALSO uses
   `createVersionResolver(fetchLatestBaileysVersion)` (line ~399) — it is affected
   too; patch before relying on bridge.js for pairing.

2. **Ordering of `requestPairingCode`:** call it ONLY after the unregistered
   handshake completes = first `connection.update` carrying a `qr` field. Calling
   it earlier makes the server reject the `link_code_companion_reg` IQ with **401**
   and mark the device logged-out (`loggedOut`).

3. **After any failed pairing round, wipe creds before reconnecting.** The half-
   registered companion keys persist in `creds.json`; a fresh socket that presents
   them gets 401 again immediately (observed: attempt #2 died at handshake with
   code=401 while attempt #1 had gotten the code out). Fix: delete
   `session/creds.json` and clear in-memory creds/preKeys, then reconnect.

4. **Server cuts unregistered pairing sockets at ~160 s** (close code **408**,
   DisconnectReason.timedOut/connectionLost — same numeric value for both). The
   issued code is void after the cut. Pairing scripts must auto-reconnect and
   issue a FRESH code each round; tell the user "only the newest code counts".

## Working script shape (wa_pair_code.mjs, live at scripts/whatsapp-bridge/)

```
makeWASocket({ auth: state /* from useMultiFileAuthState(SESSION_DIR) */,
               logger pino silent, printQRInTerminal:false, browser,
               syncFullHistory:false, markOnlineOnConnect:false,
               getMessage: async () => ({conversation:''}) })   // NO version option
→ wait for connection.update with .qr  (handshake done; ~1 s)
→ sock.requestPairingCode(phoneDigitsNoPlus)  → emit code as JSON line
→ hold up to 4 min waiting for connection==='open' (success, creds flushed after ~3 s)
→ on close/timeout: wipe creds.json + in-memory keys, reconnect, new code (max 5 rounds)
```

- Session dir: `~/.hermes/platforms/whatsapp/session/`, chmod 700; preserve an encrypted backup and re-pair through supported setup only within an authorized session-reset scope.
- Script MUST live inside the bridge directory (`scripts/whatsapp-bridge/`) — ESM
  imports resolve node_modules relative to script file location, not cwd.
- Emit machine-readable JSON lines (ts/event/code) so the agent can poll the log.

## Phone-side procedure (user enters code on the bot number itself)

Settings → Linked Devices → **Link with phone number** → enter +86 183 3016 2626
→ type the 8-char alphanumeric code when prompted. NOT the QR scan path; NOT a
login entry point. If phone-side "Linked devices" list is empty, there are no
ghost companion sessions to worry about.

## Status at last session end

Individual steps all verified (handshake OK without version; code issuance works;
auto-retry loop running). Full end-to-end pairing not yet completed — user hit a
phone-side error ("无法关联设备") after code DE854G8C was issued; phone-side root
cause not yet diagnosed. Next: get the exact screen/error text from the user.

## After successful pairing

Append to `~/.hermes/.env`: `WHATSAPP_ENABLED=true` and
`WHATSAPP_ALLOWED_USERS=<family numbers>` (then full gateway restart — see
wechat-ilink.md notes on env pickup). LLM backend must be up separately (LM
Studio is NOT auto-started on boot here).
