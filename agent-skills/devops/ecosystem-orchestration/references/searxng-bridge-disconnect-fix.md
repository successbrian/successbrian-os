# SearXNG Bridge Data Disconnect Pattern

## Problem Statement

The SearXNG bridge reads from `searxng_results` table but the collector/writer writes to `searxng_raw`. This causes the bridge to report `Found 0 items` even when thousands of search results are waiting to be processed.

## Root Cause

Multiple SearXNG collector scripts exist with inconsistent naming:
- `searxng_collector.py` → writes to `searxng_results` (older version)
- `searxng_raw_collector.py` → writes to `searxng_raw` (current, July 2026)

The bridge scripts (`bridge_routed_to_tasks.py`, `collaboration_monitor.py`) have NOT been updated to read from `searxng_raw`.

## Diagnosis

```sql
-- Check collector (where data actually lands)
SELECT COUNT(*), status FROM searxng_raw GROUP BY status;
-- Result: 974K items in various statuses, including 'pending' and 'bridged_to_tasks'

-- Check bridge (where bridge expects data)  
SELECT COUNT(*) FROM searxng_results;
-- Result: 0 rows or missing table entirely

-- Verify actual flow
SELECT notes FROM people.tasks WHERE task_type = 'qwen3.6_task' LIMIT 5;
-- Result: Notes reference 'searxng_raw' IDs, confirming bridge should read that table
```

## Fix Pattern

Update all bridge scripts to use `searxng_raw` instead of `searxng_results`:

```python
# OLD (broken)
cur.execute("SELECT * FROM searxng_results WHERE status = 'routed_to_36'")

# NEW (correct)
cur.execute("SELECT * FROM searxng_raw WHERE status = 'routed_to_36'")
```

## Related Pitfall

This same pattern appears in other pipelines:
- `msv_lookup` vs `msv_enrich` table naming drift
- `people_unified` vs `leads_db` database confusion
- Cron job path references to moved/deleted scripts

Always verify collector writes to the same table/endpoint that processor reads from.

## Verification

After fix, bridge should show matching counts:
```
searxng_raw.routed_to_36: N → people.tasks.qwen3.6_task queued: N
```

If counts diverge, there's still a disconnect.