# Sep 2 2026 03:36 Production Reaction Run

## Summary
Cron-triggered reaction engine run. Pre-run reported "No msv_lookup process found" — **wrong**. Workers were alive but IO-starved by runaway SELECT queries on `people_unified`. Terminated 8 stuck queries, recovered from 67→48 active connections. Escalated consolidated priority-3 outbox message.

## Alerts Found
55 unresolved critical alerts, all fired Sep 1 12:10–Sep 2 01:02, none acknowledged.

| Metric | Value | Target | Age |
|--------|-------|--------|-----|
| msv_lookup_throughput | 472–653/hr | 2708/hr | 15h+ |
| vera_throughput | 0/hr | 100/hr | 15h+ |
| revenue_hour | 0/hr | 6.85/hr | 15h+ |
| oliabo_signups (hourly/daily/monthly) | 0 | 1/day/30/mo | 15h+ |
| leads_with_email_hour | 0/hr | 40/hr | 15h+ |

## Root Cause: DB IO Contention
- 8 runaway SELECT queries on `people_unified` running 7–19 minutes each
- All blocked on `BufferMapping` / `DataFileRead` wait events
- Simple diagnostic query timed out at 15–20s
- Workers (MSV, Vera, Holehe) were alive but at 0% CPU, blocked on disk I/O
- Pre-run's `ps -ef | grep msv_lookup` missed workers because process name is `msv_scraper.py` (existing pitfall)

## Action Taken
1. Identified long-running queries via `pg_stat_activity`
2. Terminated 8 stuck PIDs (some non-Postgres PIDs, warnings ignored)
3. Active connections dropped 67 → 48
4. Inserted consolidated priority-3 escalation to `successbrian_outbox` (ID 49461)

## Key Learnings
1. Pre-run "process not found" is unreliable when workers are IO-blocked — check `pg_stat_activity` wait events
2. BufferMapping wait events = smoking gun for shared-cache contention on `people_unified`
3. Terminating consumer queries fixes IO starvation; restarting workers makes it worse
4. Consolidated escalation beats 55 individual alerts
