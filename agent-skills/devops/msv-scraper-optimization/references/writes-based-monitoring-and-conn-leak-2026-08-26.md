# Writes-Based Monitoring + Connection Leak Fixes (Aug 26, 2026)

Session where the user said: "I need results tracked. data added tracked. not bull
shit tracked" and "find ways to further improve all of this." Two durable lessons
emerged that apply to ANY enrichment pipeline, not just MSV.

## 1. Measure DATA WRITTEN, not task completions

**The false-green failure:** `msv_spotcheck.py` v1 counted `people.tasks` rows
`status IN ('done','completed')` and reported "healthy 12-15K/day" for 6 straight
days (Aug 19-25) while the verified scraper wrote ZERO new people/relatives — its
write path was silently skipping every profile. The metric measured the wrong thing.

**Correct metric = actual INSERTs into data tables**, each filtered by the source
tag the pipeline writes:

| Metric | Table | Filter | ts column |
|--------|-------|--------|-----------|
| new people | `people.verified_profile_map` | (any) | `created_at` |
| emails written | `people.emails` | `source='msv'` | `created_at` |
| relatives linked | `people.personal_connections` | `source='msv_verified'` | `created_at` |

**Rules:**
1. NEVER count `people.tasks` as "throughput" — done ≠ data landed.
2. Alert on ZERO writes across ALL throughput metrics for N hours, independent of
   task-completion count. The zero-write window IS the "pipeline dead" signal.
3. `verified_profile_map` growth is a *discovery* signal, not throughput — it
   legitimately stays zero while re-scraping known names. Exclude it from the
   dead-pipeline test. Throughput metrics (emails, relatives) are written on EVERY
   processed profile, new or known.

**Implementation:** `/home/successbrian/msv_spotcheck.py` v2. `DATA_METRICS` dict
drives per-table counts over 1h / since-midnight / alert-window
(`ZERO_WRITE_ALERT_HOURS=3`). Dead-pipeline = `emails` AND `relatives` both zero
for the alert window.

## 2. Table sizes dictate which counts are safe (Aug 26 2026)

`SELECT COUNT(*) ... WHERE <ts> >= NOW()-interval` is a full scan unless a matching
index exists. Table sizes:

- `people.people` = 205M rows — UNQUERYABLE by timestamp (no composite index on source+created_date)
- `people.phones` = 20M rows — same problem
- `people.emails` = 7.6M rows
- `people.personal_connections` = 3.1M rows
- `people.verified_profile_map` = 308K rows (tiny, safe)
- `people.scraped_profiles` = 0 rows (verified scraper does NOT write here — that's the OLD regular scraper's table)

**Fix — partial indexes so counts become index-only scans:**
```sql
CREATE INDEX CONCURRENTLY idx_emails_msv_created ON people.emails (created_at) WHERE source='msv';
CREATE INDEX CONCURRENTLY idx_pc_msv_verified_created ON people.personal_connections (created_at) WHERE source='msv_verified';
CREATE INDEX CONCURRENTLY idx_vpm_created ON people.verified_profile_map (created_at);
```
`CREATE INDEX CONCURRENTLY` on a hot table takes >120s — run in background (it
continues server-side after client timeout), then confirm via `pg_indexes`.

**new_people is derived from verified_profile_map**, NOT people.people: the scraper
inserts a people.people row AND a verified_profile_map row in the same transaction
(`_find_or_create_profile`), so map growth == new-person growth, and it's cheap to
count.

## 3. Alert delivery — page Telegram ONLY on CRITICAL

The writes-based check pages Brian only for the true dead-pipeline event. Degraded
(zero new-people during re-scrape) is expected — do NOT page.

```python
if level != "CRITICAL":
    return
import redis as rmod
r = rmod.Redis(host="127.0.0.1", port=6379,
               password="RedisA2A2026SecurePass", decode_responses=True)
r.lpush("successbrian:outbox", json.dumps({
    "from": "altair", "text": f"[MSV] {level}: {message}",
    "priority": 1, "urls": [],
}))
```

`successbrian-svc` pops `successbrian:outbox` and sends to Telegram. Outbox JSON
shape: `{"from": <agent>, "text": <msg>, "priority": 1|2, "urls": []}` —
priority 1 = 🔴 critical. Verify: `journalctl -u successbrian-svc | grep Delivered`.

## 4. Connection leak — async SELECT-before-await

**Symptom:** 13 `successbrian` connections `idle in transaction`, oldest 2+ min,
eventually "connection slots exhausted" (max_connections=100). Total DB lockout.

**Root cause:** the fallback name-lookup `SELECT first_name,last_name,city,state
FROM people.people WHERE id=...` in `process_single_record` ran BEFORE
`await fetch_msv_profiles()`. The implicit read transaction stayed open through the
multi-second browser fetch.

**Diagnose:**
```sql
SELECT usename, state, count(*), max(now()-xact_start) AS oldest
FROM pg_stat_activity WHERE state='idle in transaction'
GROUP BY usename, state ORDER BY oldest DESC;
```

**Fix (two rollbacks):**
1. After the fallback name-lookup SELECT, `conn.rollback()` before the await.
2. In `_find_or_create_profile`, before `return None, False` (race-loss path),
   `conn.rollback()` — the re-SELECT's implicit transaction was leaking on the
   caller's `continue`.

Post-fix: `successbrian` idle-in-transaction dropped 13 → 4, oldest 2min → 39s.

## 5. Honest write counts — rowcount, not input length

`_write_person_phones` returned `len(set(phones))` (INPUT count). With
`ON CONFLICT (person_id,phone) DO NOTHING`, re-scraped dupes write 0 rows while the
log said "added 2 phones" — same false-green class as the monitoring bug.

Fix: accumulate `cur.rowcount` (0 on conflict, 1 on insert), return that.
Live proof: first write of 3 phones → 3, re-writing same 3 → 0.
`_write_person_emails` and `_write_related_to` already counted actual inserts;
`_write_person_phones` was the straggler.

## 6. Write-path invariant — scream on silent drop

Added to `verified_msv_scraper.py` after the profile loop: if `len(profiles) > 0`
and every profile was rejected by the `@id`/`name` guard (`skipped_guard ==
len(profiles)`), log `🚨 INVARIANT VIOLATION`. This is the exact Aug-19 signature
(data scraped, nothing written, reported as success) and must not be silently
logged as "0 new persons created."

## Restart discipline

Scraper daemons load code at process start. After ANY edit to
`verified_msv_scraper.py`, restart the daemons and confirm the restart timestamp
(`systemctl show verified-msv-scraper@1 -p ActiveEnterTimestamp`) is AFTER the file
mtime (`stat -c %y`). Restart one at a time (`sudo systemctl restart
verified-msv-scraper@N`), not all at once, to avoid a thundering herd. Verify with
`journalctl -u verified-msv-scraper@1 | grep -E "NEW person|UPDATED person|Task N failed"`.

Also: `sudo systemctl enable verified-msv-scraper@{1..8}` so a reboot doesn't
silently kill the pipeline (they were `disabled` before this session).
