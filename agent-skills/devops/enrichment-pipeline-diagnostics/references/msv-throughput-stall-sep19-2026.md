# MSV Task Queue Throughput Stall — Sep 19 2026

**Date**: Sep 19, 2026 ~19:46 CDT
**Severity**: HIGH (worker audits show active workers, throughput = 0)
**Detected by**: enrichment-service-monitor --once run, followed by DB query

## Situation

All 48 enrichment services reported ACTIVE with live PIDs. However, the MSV task queue showed:

| Metric | Value |
|--------|-------|
| Pending msv_enrich tasks | 3,241,714 |
| Tasks completed (last hour) | 0 |
| New pending tasks (last hour) | ~19,000 |
| All msv-worker@1-10 status | Active |
| All msv-scraper@1-20 status | Active |
| All msv-firefox@1-8 status | Active |
| All verified-msv-scraper@1-10 status | Active |

## Diagnostic SQL

```sql
SELECT status, COUNT(*) FROM people.tasks WHERE task_type='msv_enrich' GROUP BY status ORDER BY COUNT(*) DESC;
SELECT COUNT(*) FROM people.tasks WHERE task_type='msv_enrich' AND status='completed' AND created_at >= NOW() - INTERVAL '1 hour';
SELECT COUNT(*) FROM people.tasks WHERE task_type='msv_enrich' AND status='pending' AND created_at >= NOW() - INTERVAL '1 hour';
```

## Key Insight

Service liveness does NOT equal task throughput. All workers can be running and processing nothing. Standard health monitoring confirms services are up but says nothing about whether they are actually consuming the task queue.

## Possible Causes

1. Worker task claim failure (lock contention, connection exhaustion, query timeout)
2. PostgreSQL connection pool exhaustion (50+ workers, PgBouncer pool_size=20)
3. Queue claim query degradation on 3M+ pending rows
4. Worker crash without exit (stuck in internal retry loops)
5. msv_task_queue feeder/collector stall (separate systemd units)

## Investigation Path

1. Check PgBouncer connection count vs pool capacity
2. Check msv-worker process CPU/memory
3. Check claim query performance
4. Check msv_task_queue feeder/collector status separately
5. Check worker logs

## Resolution Status

Open as of Sep 19 19:46 CDT. Workers running but not completing tasks.
