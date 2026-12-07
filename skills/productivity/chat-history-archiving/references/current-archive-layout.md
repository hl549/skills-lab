# Current archive layout (2026-08-24) — supersedes "Files on this host" in SKILL.md

The unified script `~/.hermes/scripts/chat_archive.py` now covers THREE platforms,
all under one root:

```
/data/Hermes_data/
├── whatsapp/<phone>/          explicit WA_TARGETS list (LID-aware)
├── weixin/<wxid>/             auto-discovered per user_id (strip @im.wechat)
└── qqbot/<32hex userid>/      auto-discovered per user_id  ← added 2026-08-24
```

Each account dir: `conversations.jsonl` + `transcript.md` + `.sync_state.json`,
exactly as described in SKILL.md's watchdog contract. Cron job unchanged:
`chat-archive`, no_agent, every 5m.

## QQ Bot data model line (add to "Data model" section when SKILL.md is next edited)
- `sessions.source='qqbot'` (note: 'qqbot', not 'qq'), user_id = bare 32-hex id,
  no @domain suffix. Same per-user auto-discovery pattern as WeChat: group the
  sessions query by user_id and archive one dir each. The qqbot branch in
  chat_archive.py mirrors the weixin branch verbatim (qrows / by_qqid).

## Note on stale sections in SKILL.md
- "Data model" lists sources `('whatsapp' | 'weixin' | 'cli' | ...)` — add 'qqbot'.
- "Files on this host" root line still reads `/data/Hermes_data/{whatsapp/<phone>,weixin/<wxid>}/` —
  now also includes `qqbot/<userid>/`.

## How a platform branch is added (validated procedure, 2026-08-24)
1. Check the actual source string + user_id shape in state.db first:
   `SELECT id, source, user_id FROM sessions WHERE source='<platform>'`.
2. Copy the existing auto-discovery branch (weixin), swap source/dir/label;
   add `os.makedirs(ROOT/<newdir>)`; update the module docstring Layout block.
3. Run the script manually once — expect exactly one "开始归档" line per new dir,
   exit 0; then verify rows: `wc -l /data/Hermes_data/<platform>/*/conversations.jsonl`
   and head a couple of JSONL lines to confirm content sanity.
