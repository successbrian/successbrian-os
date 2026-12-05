# Pattern 15: scraper_heartbeats Table Empty Despite Active Gateways (Sep 1 2026)

**Date:** 2026-09-01  
**Verified by:** Altair cron run + direct DB query  
**Severity:** Medium — monitoring blind spot

## Symptom

`ecosystem_central.scraper_heartbeats` exists and has the correct schema (`scraper_id`, `scraper_type`, `status`, `tasks_completed`, `blocks_hit`, `last_task_at`, `reported_at`), but contains **zero rows** for oliabo, msv, and vera scrapers — even though:
- 14+ oliabo Hermes gateways are `active (running)`
- MSV workers are producing 400+ lookups/hr
- Vera enricher is producing 12 tasks/hr

The table was clearly designed for cross-agent heartbeat monitoring, but nothing is writing to it.

## Root Cause

The gateways and workers are alive, but they are not reporting to `scraper_heartbeats`. This is either:
1. **Missing instrumentation**: Workers never call INSERT/UPDATE on `scraper_heartbeats`
2. **Disabled heartbeat**: A cron or wrapper script that was supposed to write heartbeats is not running
3. **Schema mismatch**: Workers write to a different table or schema

## Detection

```sql
-- Confirm the table exists but is empty for scrapers
SELECT scraper_type, count(*) as rows, max(reported_at) as last_report
FROM ecosystem_central.scraper_heartbeats
WHERE scraper_type LIKE '%oliabo%' OR scraper_type LIKE '%msv%' OR scraper_type LIKE '%vera%'
GROUP BY scraper_type;

-- If all counts = 0, the table is not receiving heartbeats.

-- Cross-check: are workers actually alive?
pgrep -af "msv_scraper|vera_enricher|oliabo";
systemctl list-units --type=service --state=running | grep -iE 'oliabo|msv|vera';
```

## Impact

- `production_reactions.py` cannot use `scraper_heartbeats` to detect stuck workers (Pattern 4 in `production-metrics-verification` depends on queue/worker state, but heartbeat absence means the engine has no independent liveness signal)
- Reaction engine relies on metric anomalies (throughput = 0) rather than proactive worker-down detection
- Any "is this scraper healthy?" query returns empty instead of "last seen 2 min ago"

## Fix Direction

1. **Find the heartbeat writer**: search all scripts for `scraper_heartbeats` or `INSERT INTO scraper_heartbeats`
2. **Add a lightweight cron** that updates `reported_at` for each active scraper every 5 min:
   ```sql
   INSERT INTO scraper_heartbeats (scraper_id, scraper_type, status, tasks_completed, blocks_hit, last_task_at, reported_at)
   VALUES (...)
   ON CONFLICT (scraper_id) DO UPDATE SET
     status = EXCLUDED.status,
     tasks_completed = EXCLUDED.tasks_completed,
     reported_at = NOW();
   ```
3. **Or instrument the workers directly**: add a `requests.post` or DB INSERT at the end of each worker loop iteration

## Rule

An empty `scraper_heartbeats` table with active gateways is a monitoring instrumentation gap, not a worker failure. Do not restart workers based on empty heartbeat data — verify actual process liveness first.
