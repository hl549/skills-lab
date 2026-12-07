#!/usr/bin/env python3
"""Archive WhatsApp DM conversations into /data/<phone>/ (one dir per number).

Known-good starter from a validated run. Copy to ~/.hermes/scripts/, edit the
TARGETS list, then wire it as a no_agent cron job:
  script=wa_chat_archive.py   schedule="every 5m"   no_agent=true
(NOT bare "5m" — that schedules a ONE-SHOT run 5 minutes from now.)

Behavior contract (design this way on purpose):
- Silent on success AND when there is nothing new (no stdout => cron delivers nothing).
- Prints exactly ONE line per target the first time messages are captured, then never again.
- Exits non-zero with a reason on failure so the scheduler alerts instead of failing silently.

Outputs in each /data/<phone>/:
  conversations.jsonl - full fidelity: every message (all roles) as JSON lines
  transcript.md       - human-readable dialogue only (user + assistant)
  .sync_state.json    - internal sync state (do not edit)
Timestamps are host-local time.

Data model notes:
- All conversations live in ~/.hermes/state.db (SQLite): sessions(source, user_id,
  chat_id, ...) and messages(session_id, id, role, content, timestamp).
- WhatsApp inbound senders key as phone JIDs (<phone>@s.whatsapp.net) OR LIDs
  (<digits>@lid); the bridge persists bidirectional mappings in
  whatsapp/session/lid-mapping-*.json — read live each run (LIDs can rotate on re-pair),
  and match BOTH directions.
"""
import datetime
import json
import os
import sqlite3
import sys
import tempfile

HOME = os.path.expanduser("~")
DB = os.path.join(HOME, ".hermes", "state.db")
SESSION_DIR = os.path.join(HOME, ".hermes", "whatsapp", "session")

# Edit me: (phone, label shown in notifications/transcript, who the user-side messages are from)
TARGETS = [
    {"phone": "CONFIGURED_CONTACT_PHONE", "label": "parent (妈妈)", "who": "Parent"},
    {"phone": "CONFIGURED_OWNER_PHONE", "label": "Configured owner (本人)", "who": "Haihan"},
]


def fail(msg):
    sys.stderr.write(f"wa_chat_archive: {msg}\n")
    sys.exit(1)


def current_targets(phone):
    """All identifiers a DM from this number may arrive under.

    WhatsApp sends contacts either as phone JIDs or LIDs; the bridge persists
    bidirectional mappings in lid-mapping-*.json, so read it live each run
    (a re-pair can rotate LIDs)."""
    t = {phone, phone + "@s.whatsapp.net"}
    mf = os.path.join(SESSION_DIR, f"lid-mapping-{phone}.json")  # phone -> lid
    try:
        with open(mf) as f:
            lid = str(json.load(f)).strip().strip('"')
        if lid.isdigit():
            t |= {lid, lid + "@lid"}
    except Exception:
        pass  # mapping not present yet (no message exchanged); phone match only
    return t


def atomic_write(path, text):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def archive_target(con, tgt):
    phone = tgt["phone"]
    out = f"/data/{phone}"
    state_file = os.path.join(out, ".sync_state.json")
    targets = current_targets(phone)

    qm = ",".join("?" * len(targets))
    srows = con.execute(
        f"SELECT id FROM sessions WHERE source='whatsapp' AND (user_id IN ({qm}) OR chat_id IN ({qm}))",
        tuple(list(targets) * 2),
    ).fetchall()

    if not srows:
        return  # no conversation with this number yet — silent, nothing to archive

    state = {}
    try:
        with open(state_file) as f:
            state = json.load(f)
    except Exception:
        pass

    ids = [r[0] for r in srows]
    qm2 = ",".join("?" * len(ids))
    mrows = con.execute(
        f"SELECT session_id, id, role, content, timestamp FROM messages "
        f"WHERE session_id IN ({qm2}) ORDER BY session_id, id",
        ids,
    ).fetchall()

    if not mrows:
        return  # sessions exist but no rows yet — transient, silent

    maxid = max(r[1] for r in mrows)
    if state.get("last_max_msg_id") == maxid and state.get("done"):
        return  # nothing new since last run — silent

    os.makedirs(out, exist_ok=True)
    records = []
    for sid, mid, role, content, ts in mrows:
        iso = (
            datetime.datetime.fromtimestamp(ts).isoformat(timespec="seconds")
            if ts
            else None
        )
        records.append(
            {"session": sid, "id": mid, "ts": iso, "role": role, "content": content or ""}
        )

    jl = "\n".join(json.dumps(x, ensure_ascii=False) for x in records) + "\n"
    atomic_write(os.path.join(out, "conversations.jsonl"), jl)

    md = [f"# WhatsApp conversation — {phone} ({tgt['label']})\n", f"_exported: {datetime.datetime.now().isoformat(timespec='seconds')} host-local_\n"]
    cur = None
    for x in records:
        if x["session"] != cur:
            cur = x["session"]
            md.append(f"\n## session `{cur}`\n")
        if x["role"] not in ("user", "assistant"):
            continue  # keep transcript to the actual dialogue; jsonl has full fidelity
        who = tgt["who"] if x["role"] == "user" else "Assistant"
        md.append(f"**{who}** ({x['ts']}):\n{x['content']}\n")
    atomic_write(os.path.join(out, "transcript.md"), "".join(md))

    first_catch = not state.get("notified")
    state.update(last_max_msg_id=maxid, done=True, notified=True)
    fd, tmp = tempfile.mkstemp(dir=out)
    with os.fdopen(fd, "w") as f:
        json.dump(state, f)
    os.replace(tmp, state_file)

    if first_catch:
        print(
            f"{tgt['label']} ({phone}) 的 WhatsApp 对话开始归档了 — 共 {len(mrows)} 条消息，"
            f"已存入 /data/{phone}/ (conversations.jsonl + transcript.md)，之后每5分钟自动同步。"
        )


def main():
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=15)
    except Exception as e:
        fail(f"cannot open state.db read-only: {e}")

    try:
        for tgt in TARGETS:
            archive_target(con, tgt)
    finally:
        con.close()


if __name__ == "__main__":
    main()
