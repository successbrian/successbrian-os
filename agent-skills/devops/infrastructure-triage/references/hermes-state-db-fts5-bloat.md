# Hermes state.db FTS5 Trigram Bloat (Sep 4 2026)

## Symptom
`~/.hermes/profiles/<profile>/state.db` grows to 10-15GB+ even with normal session volume. The `messages` table itself is only ~3GB at 700k messages, but the file is 4-5x larger because of **FTS5 trigram shadow tables**.

## Diagnosis
```bash
sqlite3 ~/.hermes/profiles/<profile>/state.db "
SELECT name, SUM(pgsize) as total_bytes
FROM dbstat
GROUP BY name ORDER BY total_bytes DESC LIMIT 10;
"
```
Look for these tables (all start with `messages_fts_trigram_`):
- `messages_fts_trigram_data` — typically **4-5GB**
- `messages_fts_trigram_content` — typically **2GB**
- `messages_fts_trigram_docsize`, `messages_fts_trigram_idx`, `messages_fts_trigram_config`

Together: **~8.5GB of trigram index bloat per profile** that's mostly unused for normal session_search.

The non-trigram `messages_fts*` tables also exist (~2.7GB combined) but the trigram variant is the worst offender.

## Why it grows
Hermes's `messages` table has FTS5 triggers that index every insert into BOTH the standard FTS index AND the trigram (3-char substring) FTS index. Trigram is overkill for normal session_search queries and balloons 2-3x the storage cost.

## Fix (CAREFUL — destroys FTS, may break session_search)
Tested partially Sep 4 2026 on altair profile. Procedure:

```bash
# 1. Stop the gateway and any cron jobs touching state.db
systemctl stop hermes-gateway-<profile>.service
# Also kill any background hermes processes writing to this DB
pkill -f "hermes.*<profile>"

# 2. Checkpoint WAL first (otherwise changes may not be visible)
sqlite3 ~/.hermes/profiles/<profile>/state.db "PRAGMA wal_checkpoint(TRUNCATE);"

# 3. Drop trigram tables (FTS5 virtual table must be dropped LAST,
#    but each shadow table can be dropped individually)
sqlite3 ~/.hermes/profiles/<profile>/state.db "
DROP TABLE messages_fts_trigram_data;
DROP TABLE messages_fts_trigram_content;
DROP TABLE messages_fts_trigram_docsize;
DROP TABLE messages_fts_trigram_idx;
DROP TABLE messages_fts_trigram_config;
DROP TABLE messages_fts_trigram;
"

# 4. Reclaim space (this can take 5-10 min on 12GB DB)
sqlite3 ~/.hermes/profiles/<profile>/state.db "VACUUM;"
```

Expected: file shrinks from ~12GB to ~3-4GB.

## Pitfalls
- **VACUUM is SLOW on 10GB+ DB.** 180s foreground timeout is too short. Always run with `timeout=600` or as a background process.
- **DO NOT** try `DROP TABLE messages_fts_trigram;` first alone — it fails with "table may not be dropped" because the shadow tables have foreign key relationships.
- **FTS triggers still exist** after drop, so new inserts will re-create the trigram tables and re-bloat. Either:
  1. Drop the triggers too (`messages_fts_trigram_insert`, `messages_fts_trigram_delete`, `messages_fts_trigram_update`) — BUT verify session_search still works first
  2. Accept periodic re-trim (run cleanup every 2-3 months)
- **State.db may be locked** by running gateway. Stop it first or VACUUM fails silently.
- **Test on a copy first** — copy the DB to /tmp, try the fix there, verify session_search still works before touching production.

## Verifying session_search still works
```bash
python3 -c "
from hermes_tools import session_search
r = session_search(query='test', limit=1)
print(r)
"
```

## Secondary cleanup (also tested Sep 4)
- Delete duplicate assistant messages: same session_id + same content = duplicate. Keep lowest id.
  ```sql
  DELETE FROM messages WHERE id IN (
    SELECT id FROM (
      SELECT id, ROW_NUMBER() OVER (
        PARTITION BY session_id, role, content ORDER BY id
      ) as rn
      FROM messages
      WHERE role='assistant' AND content IS NOT NULL AND LENGTH(content) > 1000
    ) WHERE rn > 1
  );
  ```
- Reclaim 200-300MB. 833 duplicate groups found in altair profile on Sep 4 2026.
- Delete old sessions (>30 days) and their messages. ~218MB reclaimable in altair.

## Related quick wins (system-wide cleanup)
- `pkill -f "hermes.*gateway.*--replace"` — kills gateway restart loops consuming 3GB+ RAM. Verify with `ps aux | grep --replace` first.
- `journalctl --vacuum-time=7d` — frees 2GB if journal not already rotated
- Clean `/tmp/*` old build/test dirs (`git_mfgb`, `ai_r2_*`, `blogscout_*`, etc.) — 20+ GB on K11
- `ollama rm <unused-model>` — dead models like `deepseek-r1:32b`, `gemma4:*`, `qwen3:8b` add up to 100+ GB
