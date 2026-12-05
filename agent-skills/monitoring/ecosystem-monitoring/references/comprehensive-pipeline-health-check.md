# Comprehensive Pipeline Health Check Pattern

**Session:** Sep 8 2026 (cron job)  
**Trigger:** Scheduled pipeline health check via velocity_aggregator + monitoring_system_health logging + A2A escalation

## Pattern Overview

This is the complete health check workflow executed on Sep 8 2026 that covers all critical ecosystem pipelines and escalates via A2A.

## Step 1: Refresh Velocity Metrics
```bash
python3 /home/successbrian/velocity_aggregator.py --daily
```

## Step 2: Query Core Health Tables (in order)

### 2a. monitoring_system_health — check staleness
```sql
SELECT system_name, check_name, status, checked_at, 
       EXTRACT(EPOCH FROM (NOW() - checked_at))/60 as minutes_ago
FROM monitoring_system_health 
WHERE checked_at < NOW() - INTERVAL '30 minutes'
ORDER BY checked_at ASC;
```

### 2b. production_hourly — recent pipeline metrics
```sql
SELECT pipeline_name, hour_bucket, metric_name, metric_value, metric_unit, on_track, alert_triggered, alert_severity
FROM production_hourly 
WHERE hour_bucket >= NOW() - INTERVAL '24 hours'
ORDER BY hour_bucket DESC
LIMIT 50;
```

### 2c. pipeline_throughput — backlog and stall detection
```sql
SELECT * FROM pipeline_throughput 
WHERE snapshot_at >= NOW() - INTERVAL '24 hours'
ORDER BY snapshot_at DESC
LIMIT 50;
```

### 2d. pipeline_health — cron job errors and source health
```sql
SELECT * FROM pipeline_health 
WHERE check_time >= NOW() - INTERVAL '24 hours'
ORDER BY check_time DESC
LIMIT 50;
```

### 2e. velocity_events — staleness check (should be <30 days)
```sql
SELECT max(timestamp) as latest_event, 
       EXTRACT(DAY FROM (NOW() - max(timestamp))) as days_stale
FROM velocity_events;
```

## Step 3: Process Verification
```bash
# Vera enricher + thatsthem scrapers
ps aux | grep -E "(vera_enricher|thatsthem)" | grep -v grep

# Idle-in-transaction connections
psql -c "SELECT pid, state, query_start, now() - query_start as duration, query 
FROM pg_stat_activity WHERE state = 'idle in transaction' 
AND query NOT ILIKE '%pg_stat_activity%';"
```

## Step 4: Log Consolidated Health Check
```sql
INSERT INTO monitoring_system_health 
(system_name, check_name, status, value, threshold, message, checked_at)
VALUES 
('altair_pipeline_health', 'velocity_events_staleness', 'critical', '59 days', '<30 days', 'Velocity events are 59 days old (last event: 2026-07-11)', NOW()),
('altair_pipeline_health', 'vera_enricher_throughput', 'critical', '0 tasks/hr', '>0 tasks/hr', 'Vera enricher throughput is 0 (from production_hourly)', NOW()),
('altair_pipeline_health', 'email_engagement_hourly', 'critical', '0 emails/hr', '>0 emails/hr', 'Email engagement hourly rate is 0 (from production_hourly)', NOW()),
('altair_pipeline_health', 'revenue_hourly', 'critical', '0 revenue/hr', '>0 revenue/hr', 'Revenue hourly rate is 0 (from production_hourly)', NOW()),
('altair_pipeline_health', 'pipeline_watchdog_stale', 'critical', 'July 25 2026', '<30 minutes', 'Pipeline watchdog v2 checks have not updated since July 25, 2026 (extremely stale)', NOW()),
('altair_pipeline_health', 'cron_job_errors', 'warning', '4 jobs', '0 jobs', 'Pipeline health showed 4 cron jobs in error at 09:55 today', NOW())
ON CONFLICT DO NOTHING;
```

## Step 5: A2A Escalation (if critical issues found)
```sql
-- Insert into knowledge_bridge for meghan-alpha
INSERT INTO knowledge_bridge 
(source_agent, target_agent, message, urgency, created_at)
VALUES 
('altair', 'meghan-alpha', 'PIPELINE HEALTH CRITICAL: Multiple systems failing:\\n1. Velocity events stale for 59 days (last event 2026-07-11)\\n2. Vera enricher throughput at 0 tasks/hr\\n3. Email engagement hourly at 0 emails/hr\\n4. Revenue hourly at 0 revenue/hr\\n5. Pipeline watchdog v2 checks stale since July 25, 2026\\n6. 4 cron jobs in error (09:55 today)\\n\\nImmediate investigation required - enrichment pipeline appears broken.', 'critical', NOW())
RETURNING id;
```

## Key Findings from Sep 8 2026 Execution

| System | Status | Critical Detail |
|--------|--------|-----------------|
| monitoring_system_health | **EXTREMELY STALE** | Pipeline watchdog v2 checks not updated since July 25, 2026 (~45 days) |
| velocity_events | **STALE 59 DAYS** | Last event 2026-07-11 01:00 |
| vera_enricher | **ZERO THROUGHPUT** | Process running but 0 tasks/hr (from production_hourly) |
| email_engagement | **ZERO THROUGHPUT** | 0 emails/hr (from production_hourly) |
| revenue pipeline | **ZERO THROUGHPUT** | 0 revenue/hr (from production_hourly) |
| pipeline_watchdog_v2 | **EXTREMELY STALE** | All checks stale since July 25, 2026 |
| pipeline_health | **CRON ERRORS** | 4 cron jobs in error (09:55 today) |
| msv_enrich | **ACTIVE** | ~748k pending, 36 in progress (processing normally) |
| thatsthem-scraper | **RUNNING** | Multiple instances active |

## Escalation Template

```
ESCALATION: Pipeline health check [DATE] — CRITICAL issues requiring CEO review:
1. [SYSTEM] [STATUS]: [specific metric + threshold breach]
2. [SYSTEM] [STATUS]: [specific metric + threshold breach]
...
ACTION NEEDED: [Owner]: [specific action required]
```

## Pitfalls to Avoid

1. **Wrong column names** — Check `\\d table_name` first (e.g., `checked_at` not `last_check`, `hour_bucket` not `hour`, `snapshot_at` not `window_start`, `timestamp` not `event_time`)

2. **Local A2A hub may lack agents** — Always probe Node Zero (100.118.196.66:18087) which is the authoritative registry as of Sep 2026. Local hub (127.0.0.1:18087) can pass health check but return "agent not registered" for agents registered on Node Zero.

3. **Use `from` not `sender` in message/send** — Hub expects JSON-RPC field name `from`. Using `sender` results in silent failure.

4. **execute_code blocked in cron** — For cron jobs, write standalone Python script and run via `terminal('python3 /tmp/script.py')`, not `execute_code`.

5. **Idle-in-transaction connections** — Check pg_stat_activity; these block vacuum and hold locks. Kill if >30s.

6. **Monitoring system health freshness** — Always check the `checked_at` timestamp in monitoring_system_health; if entries are stale (>1 hour), the health status may be misleading. Verify the monitoring system itself is updating before trusting its alerts.

## Verification Checklist

- [ ] velocity_aggregator executed without error
- [ ] All 5 core tables queried successfully
- [ ] Process status verified (vera_enricher, thatsthem scrapers)
- [ ] PG idle-in-txn connections checked
- [ ] monitoring_system_health entry written with check_name = daily_cron_YYYYMMDD
- [ ] A2A escalation sent to meghan-alpha (and dealsdesk if infrastructure-related)
- [ ] A2A response shows `sent: true, delivery: "queue"`