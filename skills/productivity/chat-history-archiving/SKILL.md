---
name: chat-history-archiving
description: Use when archiving or recovering chat history.
version: 2.0.0
---


# Chat history archiving

Triggers: state.db backup, archive conversations, migrate chat archive, history recovery, cleanup archived messages.

## Shared archive procedure

1. Identify the actual platform/profile/database and account scope. Inspect its live SQLite schema; historical Hermes sessions/messages fields are not universal. Match user_id and chat_id with current authorized phone/JID/LID mappings; aliases can rotate. Count actual messages of every role rather than trusting cached message_count. Preserve timestamps in UTC and original values.
2. Preflight Python 3.11+ standard library SQLite, source access and output free space. Set SKILL_ROOT to this directory. The bundled helper opens the source read-only, uses SQLite backup (including committed WAL content), checks snapshot integrity and exports all user tables/columns with explicit BLOB encoding. It never edits the source. This full-snapshot implementation loads rows into memory; for large databases use a reviewed streaming adaptation and sufficient disk space. Account filtering is a separate view, not deletion from the full backup.
3. Run `python "$SKILL_ROOT/scripts/archive_sqlite.py" --db /chosen/profile/state.db --out /chosen/archive --source-id profile-stable-id`. Each content version has an immutable directory with snapshot.sqlite, conversations.jsonl and manifest.json. Existing historical versions survive source deletion/edits. Every successful new snapshot is reopened and compared row-for-row; unchanged runs verify stored hashes, emit nothing and exit zero. Errors go to stderr and exit nonzero. No unchanged-max-ID shortcut misses edited rows.
4. Derive a user/assistant transcript from the archived messages while retaining full roles/tool content in the machine archive. Reopen it, compare representative boundaries/timestamps and counts to the archive; do not describe derived dialogue as a full-fidelity backup.
5. For requested recurring sync, configure the available scheduler only after a manual run. Record timezone, returned recurring flag/next execution and command path. Check a later tick, stderr/exit status and new/unchanged behavior. Historical Hermes `every 5m`/no_agent semantics are unverified (2026-10-28) until inspected on the target scheduler. Avoid repeated notifications when unchanged.

## Migration variant

Stop or repoint the existing writer before moving directories; verify destination hashes/counts and one scheduler tick before retiring a duplicate. Keep the old archive until readback succeeds. Do not infer duplicate safety from directory names or mtimes.

## Recovery variant

Report “not found in this database/profile/account scope” with the query and row counts. Empty sessions do not prove data never existed. Check the correct account/profile, actual message rows, export coverage, verified backups and user-selected likely archive/trash locations. Preserve original evidence; recovered tool-output fragments may be partial and must be labeled as such. Never claim complete recovery from a plausible transcript alone.

## Cleanup variant

Only perform source cleanup within the user's explicit deletion scope. First produce a dry-run candidate list of message primary keys plus hashes of every stored column, matching an independently verified immutable snapshot; retain unmatched/changed rows. Stop writers or use a transaction with a fresh row comparison before each parameterized deletion. Foreign keys/session dependencies must be handled according to the actual schema. Verify retained rows, affected counts and integrity after commit; preserve the full pre-delete snapshot and dry-run manifest for recovery. VACUUM is a separate optional blocking maintenance operation with extra disk needs. No cleanup script is presumed available and no deletion is performed by the bundled archiver.
