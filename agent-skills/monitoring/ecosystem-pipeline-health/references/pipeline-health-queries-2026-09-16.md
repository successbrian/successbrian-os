# Pipeline Health Check — Reference Queries

Session: 2026-09-16 15:13 CDT. Verified working queries against ecosystem_central.

## Connection
```bash
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d ecosystem_central
```

## All 6 Checks (verified)

### Velocity Metrics (current week)
```sql
SELECT week_start, stream, deals_entered, deals_qualified, deals_flipped, total_profit_usd
FROM velocity_metrics
WHERE week_start = (SELECT MAX(week_start) FROM velocity_metrics)
ORDER BY stream;
```

### Monitoring System Health (stale check)
```sql
SELECT id, system_name, check_name, status, checked_at
FROM monitoring_system_health
ORDER BY checked_at DESC LIMIT 10;
```

### Production Hourly (critical alerts only)
```sql
SELECT pipeline_name, metric_name, metric_value, hour_bucket,
       on_track, alert_triggered, alert_severity
FROM production_hourly
WHERE hour_bucket = (SELECT MAX(hour_bucket) FROM production_hourly)
  AND alert_triggered = TRUE
ORDER BY recorded_at DESC;
```

### Pipeline Throughput (recent snapshots)
```sql
SELECT snapshot_at, pipeline_name, pending_count, in_progress_count,
       daily_target, hourly_actual_last1h, on_track, completed_today, cf_blocks_today
FROM pipeline_throughput
WHERE snapshot_at > NOW() - INTERVAL '6 hours'
ORDER BY snapshot_at DESC;
```

### Pipeline Health (cron errors)
```sql
SELECT check_time, period, total_new_names, sources_active, sources_error,
       alert_triggered, alert_reason
FROM pipeline_health
ORDER BY check_time DESC LIMIT 10;
```

### Velocity Events (staleness per stream)
```sql
SELECT stream, event_type, COUNT(*), MAX(timestamp) AS latest, MIN(timestamp) AS earliest
FROM velocity_events
GROUP BY stream, event_type
ORDER BY stream, event_type;
```

### Process Check
```bash
ps aux | grep -E 'vera_enricher|thatsthem-scraper|thatsthem_slow' | grep -v grep
```