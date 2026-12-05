# Pipeline Health Check Framework

Systematic 6-dimension health check for the SuccessBrianOS ecosystem. Run via `velocity_aggregator.py --daily` or manual queries.

## 6 Dimensions

### 1. monitoring_system_health — Stale Entries (>30min)
```sql
SELECT system_name, check_name, status, value, message, checked_at
FROM monitoring_system_health
WHERE checked_at < NOW() - INTERVAL '30 minutes'
ORDER BY checked_at DESC;
```
**Action**: If all rows are stale, the monitoring writer is stalled. Insert a fresh entry immediately.

### 2. production_hourly — Recent Data
```sql
SELECT pipeline_name, metric_name, metric_value, recorded_at, on_track, alert_triggered
FROM production_hourly
WHERE recorded_at >= NOW() - INTERVAL '6 hours'
ORDER BY recorded_at DESC
LIMIT 20;
```
**Red flags**: No rows in 6h, revenue_hour=0, revenue_day=0 while data exists for other metrics.

### 3. pipeline_throughput — Stalls
```sql
SELECT snapshot_at, pipeline_name, pending_count, in_progress_count,
       daily_target, hourly_actual_last1h, on_track, completed_today, notes
FROM pipeline_throughput
ORDER BY snapshot_at DESC
LIMIT 15;
```
**Red flags**: in_progress_count=0 with hourly_actual_last1h=NULL, pending_count growing, completed_today=0.

### 4. pipeline_health — Cron Job Errors
```sql
SELECT check_time, period, total_new_names, sources_active, sources_error,
       alert_triggered, alert_reason
FROM pipeline_health
ORDER BY check_time DESC
LIMIT 20;
```
**Red flags**: sources_error>0 persistent across 4+ hourly checks, total_new_names declining, alert_triggered=true.

### 5. Worker Processes — vera_enricher + thatsthem-scraper
```bash
ps aux | grep -E 'vera_enricher|thatsthem' | grep -v grep
```
**Check**: Are processes running? Are they supervised by systemd? `systemctl is-active vera_enricher` and similar. Running but systemd-inactive = no crash recovery.

### 6. velocity_events — Staleness (<30 days)
```sql
SELECT stream, event_type, COUNT(*) as cnt,
       MIN(timestamp) as oldest, MAX(timestamp) as newest
FROM velocity_events
GROUP BY stream, event_type
ORDER BY oldest ASC;
```
**Threshold**: Latest event must be <30 days old. All streams at zero events = critical stall.

## Escalation Workflow

When critical issues found:
1. Log to `monitoring_system_health` (INSERT row)
2. Escalate to meghan-alpha via `knowledge_bridge` (urgency='critical')
3. Broadcast to fleet via `knowledge_bridge` (target='all')
4. Write dream to `agent_dreams`
5. Write entry to `second_brain` (category='pipeline-health')

## Connection Note

If `velocity_aggregator.py` fails with `trust authentication failed` on port 6432:
- Root cause: `postgres` user missing from `/etc/pgbouncer/userlist.txt`
- Fix: Run with `PGPORT=5432` to bypass PgBouncer
