# Freeze Assessment — Targeted SQL Queries

These queries are scoped to prevent the massive-output problem (production_hourly returns 758K+ chars when unscoped). Always use targeted filters in cron sessions.

## Query 1: Acknowledged+unresolved alerts with cooldown status
```sql
SELECT id, pipeline_name, metric_name, current_value, threshold_value,
       severity, triggered_at, acknowledged_at, resolved,
       EXTRACT(EPOCH FROM (NOW() - acknowledged_at))/3600 AS cooldown_hours
FROM public.production_alerts
WHERE resolved = false AND acknowledged = true
ORDER BY acknowledged_at DESC;
```
Output: concise table of active-but-acknowledged alerts with hours-in-cooldown.

## Query 2: Latest production_hourly bucket — confirmed problems only
```sql
SELECT pipeline_name, metric_name, metric_value, alert_severity, recorded_at
FROM public.production_hourly
WHERE hour_bucket = (SELECT max(hour_bucket) FROM public.production_hourly)
  AND alert_triggered = true
ORDER BY alert_severity DESC, metric_name;
```
**Critical**: This query is scoped to `alert_triggered = true` — without this filter, production_hourly returns 758K+ chars of all historical data.

## Query 3: Outbox cooldown check (6h window)
```sql
SELECT pa.pipeline_name, pa.metric_name,
  (SELECT count(*) FROM successbrian_outbox so
   WHERE so.agent='altair'
     AND so.message_text LIKE '%PRODUCTION ALERT%'
     AND so.message_text LIKE '%' || pa.pipeline_name || '.' || pa.metric_name || '%'
     AND so.created_at > NOW() - INTERVAL '6 hours') AS esc_6h
FROM public.production_alerts pa
WHERE pa.resolved = false AND pa.acknowledged = true;
```
**Note**: Use SQL-native `NOW() - INTERVAL` expressions, NOT Python datetime parameters — Python UTC datetimes misalign against DB-stored timestamps (confirmed Sep 19 2026).

## Query 4: Vera pending task count (idle vs stuck)
```sql
SELECT count(*) FROM ecosystem_central.pipeline.tasks
WHERE task_type='vera_enrich' AND status='pending';
```
0 = IDLE (restart futile), >0 = has work (restart meaningful).
**Important**: Query `ecosystem_central.pipeline.tasks` (has `task_type` column), NOT `ecosystem_central.public.tasks` (uses `worker_type` instead).

## Query 5: Fresh unacknowledged alerts (genuinely new)
```sql
SELECT pipeline_name, metric_name, current_value, threshold_value, severity, triggered_at
FROM public.production_alerts
WHERE acknowledged = false AND resolved = false
ORDER BY triggered_at DESC;
```
If 0 rows — no genuinely new alerts. Cross-check with outbox for recent escalations.
