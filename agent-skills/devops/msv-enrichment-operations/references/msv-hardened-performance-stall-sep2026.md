# MSV Hardened Scraper Performance Stall — Sep 5 2026

## What Happened
**Initial burst (04:29–04:30):** 4 workers at ~25 profiles/min/worker = ~100/min total. ✅ Excellent.
**Stall (04:30–now):** 0 enrichments/min. Workers stuck on two slow queries.

## Root Cause: Two Slow Queries

### 1. Candidate Selection Query (833s / 13+ minutes)
```sql
SELECT p.id, p.first_name || ' ' || p.last_name AS full_name, ...
FROM people.people p
WHERE p.primary_email IS NULL
```
- **Seq scan on 210M rows** — no usable index
- Partial index `idx_people_no_email_name_pattern` requires name regex patterns the query doesn't have
- Workers run this AFTER each batch to find more work

### 2. Task Claiming Query (120s / 2 minutes)
```sql
SELECT id FROM people.tasks 
WHERE task_type = 'msv_lookup_hardened' AND status = 'pending'
ORDER BY id LIMIT 32 FOR UPDATE SKIP LOCKED
```
- Large table + `FOR UPDATE SKIP LOCKED` contention

## Current State
| Metric | Value |
|--------|-------|
| Workers | 4 (msv-hardened@1..4) |
| Queue depth | 4,920 tasks stuck in "processing" |
| msv_queue pending | 41,720 (unused) |
| Enrichment rate | 0/min (stalled) |
| Last enrichment | 04:30:26 |

## Optimizations Needed

### Immediate (Index Fixes)
```sql
-- 1. Task claiming: partial index for FOR UPDATE SKIP LOCKED
CREATE INDEX CONCURRENTLY idx_tasks_msv_hardened_pending 
ON people.tasks (id) 
WHERE task_type = 'msv_lookup_hardened' AND status = 'pending';

-- 2. Candidate selection: use msv_queue instead (41,720 pending tasks)
-- OR add proper index for the candidate query:
CREATE INDEX CONCURRENTLY idx_people_no_email_candidate 
ON people.people (id) 
WHERE primary_email IS NULL;
```

### Architectural (Better Task Source)
The **`msv_queue` table has 41,720 pending tasks** — workers should pull from there instead of scanning `people.people`:
- `msv_queue` is purpose-built, smaller, indexed
- Current code uses `people.tasks` but stuck query scans `people.people` directly
- **Disconnect**: Task creation uses one table, workers use another

### Code-Level Fixes
1. **Worker code fix**: Change candidate selection to use `msv_queue` or `people.tasks` with proper index
2. **Batch size tuning**: `MSV_BATCH_SIZE=32` is fine, but `MSV_SLEEP_IDLE=5s` adds latency
3. **Connection pooling**: Workers open/close DB connection per batch — use PgBouncer (port 6432) persistently
4. **Headless optimization**: `MSV_HEADLESS=true` is good, but consider `--disable-gpu --no-sandbox` flags

### Scraper Code Discrepancy
The stuck query (`SELECT p.id... FROM people.people WHERE primary_email IS NULL`) **does not appear** in `/home/people_enricher/scrapers/msv_hardened/msv_hardened_scraper.py`. That file claims tasks from `people.tasks` table. The stuck query may be from an older variant or a different code path.

## Recommendation Priority
| Priority | Action | Impact |
|----------|--------|--------|
| 1 | Add partial index on `people.tasks` for pending msv tasks | Fixes 120s claim query |
| 2 | Redirect candidate selection to `msv_queue` table | Eliminates 833s seq scan |
| 3 | Verify worker code matches what's deployed | Root cause confirmation |
| 4 | Consider `msv_queue` as primary task source | Cleaner architecture |

## New Ideas for Further Speedup
1. **Parallel page contexts**: Single browser, multiple contexts (already done — 1 browser per batch)
2. **Request interception**: Block images/CSS/fonts in Playwright to speed page loads
3. **Profile caching**: Cache MSV search results for common names (dedup before scrape)
5. **Proxy rotation**: Add residential proxies to reduce Cloudflare challenges (currently 0 proxies)
6. **Async HTTP fallback**: Try direct HTTP API before Playwright for known profiles

## Bottom Line
The scraper itself (~25 profiles/min/worker) is solid for a Cloudflare-bypassing browser scraper. The stall is purely a **task queue/indexing issue** — fix the two slow queries and throughput will return to ~100/min across 4 workers.