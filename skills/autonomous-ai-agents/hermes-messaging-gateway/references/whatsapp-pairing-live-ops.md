> Historical adapter reference; unverified (2026-10-28) against the current Hermes version. Parameterize identities and use supported authorized configuration paths. SKILL.md governs.

# WhatsApp pairing — live-ops lessons (2026-08-20 session 2)

Companion to `whatsapp-baileys-pairing.md`. New findings from the second
pairing attempt on this host.

## Retry-loop bug: never mutate auth state in place

After a failed round, deleting keys off the existing `state` object returned by
`useMultiFileAuthState()` (e.g. `delete state.creds.noiseKey`) makes every later
attempt crash inside Baileys' `requestPairingCode` with:

```
Cannot read properties of undefined (reading 'public')
```

→ handshake then times out at 60 s and NO pairing code is ever issued (observed:
attempts 2–5 all dead this way). Correct pattern: on each retry, delete
`session/creds.json` from disk AND re-call `useMultiFileAuthState(SESSION_DIR)`
to build a brand-new state object before `makeWASocket`.

## Confirmed server behavior (payload text)

The ~160 s unregistered-socket cut arrives as close code **408** with payload:

```json
{"statusCode":408,"error":"Request Time-out","message":"QR refs attempts ended"}
```

So "QR refs attempts ended" is the timeout itself, not a QR-specific failure of
the pairing-code flow. Any unregistered socket (pairing code or QR) dies here;
auto-reconnect + fresh code per round is mandatory.

## Phone-side flow for self-linking (bot number ↔ bot number)

Because `requestPairingCode` embeds the phone JID in the companion-reg IQ, the
WA app does NOT ask for a phone number or an SMS verification — after
fingerprint/biometric auth it goes straight to the 8-char code input. If the user
asks "I didn't get the enter-your-number step, is this normal?" → YES, that's
the correct flow; reassure them and hand over the latest code.

The error text

> 关联失败，请检查设备上的电话号码是否正确，或获得新的验证码

is what an EXPIRED (post-160 s) code produces. It looks like a number typo but is
purely staleness — do not chase phone-number or account-side causes first; check
the server log for the 408 cut and issue a fresh code.

## Operational pattern that works with this user

The user navigates on the phone in real time, so they keep missing the window:
by the time they reach the code screen, the issued code is already void → repeat
"关联失败". Better sequence for future attempts:

1. Have the user PRE-NAVIGATE first: open 设置 → 关联设备 → 使用手机号关联, get
   through biometric auth, and stop AT the code-input screen (with an old/void
   code typed or blank), BEFORE the new socket is started.
2. Then start `wa_pair_code.mjs` fresh and hand over the first emitted code.
3. User types it immediately; window (~160 s) is plenty.

If they can't pre-navigate, keep the auto-retry loop running and only message
them when a NEW code line appears in `/tmp/wa_pair.log`; always emphasize "only
the newest code counts".
