> Historical adapter reference; unverified (2026-10-28) against the current Hermes version. Parameterize identities and use supported authorized configuration paths. SKILL.md governs.

# Per-contact conversation archive (state.db → /data/<phone>/) — validated 2026-08

## What & why
User wants each WhatsApp contact's full DM history kept in its own directory on a big
disk (`/data/<phone>/`), separate from Hermes' own storage. Do NOT move or fork
Hermes' state DB — export it with a read-only watchdog script.

## Data model (verified)
- `~/.hermes/state.db` is SQLite; everything lives there.
  - `sessions`: id, source ('whatsapp'), user_id, chat_id, display_name, title, message_count
  - `messages`: session_id, id, role, content, timestamp
- WhatsApp inbound senders key as phone JIDs (`<phone>@s.whatsapp.net`) OR LIDs
  (`<digits>@lid`). The bridge persists bidirectional maps in
  `~/.hermes/whatsapp/session/lid-mapping-*.json` — e.g.
  `lid-mapping-CONFIGURED_CONTACT_PHONE.json -> "CURRENT_LID"` (phone→LID) and the `_reverse` file.
  Read these LIVE each run: LIDs can rotate on re-pair, so a hardcoded LID goes stale.

## Watchdog design contract (all of this was validated in production)
- Cron job: `no_agent=true`, `script=<name>.py`, **`schedule="every 5m"`** — see the
  schedule pitfall below; bare `"5m"` is a one-shot.
- Open state.db read-only with a timeout:
  `sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=15)` (state.db is live; never write it).
- Per target: match sessions by BOTH phone and LID in user_id AND chat_id.
- Outputs per `/data/<phone>/`:
  - `conversations.jsonl` — full fidelity, every message all roles, one JSON object/line
    (session, id, ts ISO local, role, content). Rewrite whole file each sync (atomic).
  - `transcript.md` — dialogue only (role user + assistant), human-readable.
  - `.sync_state.json` — `{last_max_msg_id, done, notified}`; skip work when max message id unchanged.
- Atomic writes: `tempfile.mkstemp(dir=OUT)` → write → `os.replace`. Never partial files on /data.
- Silence contract (critical for no_agent jobs): empty stdout = nothing delivered.
  - Nothing new since last run → print nothing, exit 0.
  - No conversation with that number yet → print nothing, exit 0.
  - FIRST capture per target → print exactly one line (Chinese on this host), then set notified=true forever after.
- Failure contract: any real error (DB unreadable etc.) → stderr + `sys.exit(1)` so the
  scheduler sends an alert instead of failing silently.

## Validation record
- Empty state (contact never messaged): exit 0, zero output — correct silent no-op.
- Existing session (owner's own DMs, 120 rows at first sync): exported correctly in one run;
  transcript.md readable from the very first message with local timestamps.
- Second run immediately after: exit 0, zero output — steady-state silence confirmed.
- Multi-target extension (added a second number to an existing single-target script): just
  loop TARGETS with per-target state files; no interaction between targets.

## Scheduling pitfall that cost a round-trip (verified live)
`cronjob(action='create', schedule="5m")` created `repeat: once, next_run_at = now+5m`.
Bare intervals are ONE-SHOT. Fix: `schedule="every 5m"` (+ `repeat=0` or omit for forever).
Always check the returned job object's `repeat` field after create/update.

## Files on this host (as of 2026-08)
- Live script: `~/.hermes/scripts/wa_chat_archive.py` — multi-target, TARGETS list at top.
- Cron job: name `wa-chat-archive`, no_agent, every 5m, deliver origin (only fires a message on first-catch or failure).
- Archived dirs: `/data/CONFIGURED_CONTACT_PHONE/` (parent — starts filling when she messages),
  `/data/CONFIGURED_OWNER_PHONE/` (owner).
