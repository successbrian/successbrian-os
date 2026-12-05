# Freeze-State Protocol

Documents the freeze-state scenario recurring Sep 16, 17, 18 2026. When dry-run shows no alerts but ecosystem is broken, follow this protocol.

## Definition

All true: dry-run returns no alerts; all alerts acknowledged+unresolved; restart target idle or in cooldown; other metrics diagnostic-only.

## Verification Queries

Step 1 - unacknowledged alerts: SELECT count(*) FROM production_alerts WHERE resolved=false AND acknowledged=false; (expect 0)

Step 2 - Vera pending tasks: SELECT count(*) FROM pipeline.tasks WHERE task_type='vera_enrich' AND status='pending'; (0 = IDLE, restart futile)

Step 3 - cooldown check: SELECT message_text FROM successbrian_outbox WHERE message_text LIKE '%PRODUCTION ALERT%' AND (message_text LIKE '%revenue.%' OR '%vera.%' OR '%email_engagement.%' OR '%oliabo%') ORDER BY created_at DESC;

Step 4 - cascade: SELECT count(*) FROM velocity_events WHERE timestamp > NOW() - INTERVAL '7 days'; (0 = dead)

Step 5 - latest hourly: SELECT pipeline_name, metric_name, metric_value, alert_triggered, alert_severity FROM production_hourly WHERE hour_bucket = (SELECT max(hour_bucket) FROM production_hourly) AND alert_triggered = true ORDER BY alert_severity DESC;

## Resolution Path

1. Vera idle (0 pending) - upstream task creation problem, do NOT restart
2. Velocity events 0 - cascade dead, Vera fix won't help until tasks created
3. Revenue 0 - diagnostic-only, in cooldown
4. Email 0 - shares Vera cascade root cause, recovers when Vera recovers
5. MSV - check if recovered (no longer alerting)

## Escalate to Brian When

- Vera gains pending tasks and throughput still 0 (genuine stuck)
- Cooldown expires AND recovery attempted but failed
- New unacknowledged alert after recovery attempt
- Velocity events 0 for >48h with no task creation
