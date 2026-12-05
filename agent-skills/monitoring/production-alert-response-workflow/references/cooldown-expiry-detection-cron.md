# Cooldown Expiry Detection in Cron Mode

## Problem
When `production_reactions.py --dry-run` returns "No active alerts to react to" (all alerts acknowledged), but live DB shows metrics are still failing, the cron agent must independently determine which metrics have expired cooldowns and are eligible for escalation/fix.

## Detection Method (Sep 20 2026 confirmed)
When dry-run is empty, cross-check live DB and outbox per-metric:

```sql
-- Step 1: Get latest production_hourly with alert_triggered=true
SELECT pipeline_name, metric_name, metric_value, threshold_value
FROM production_hourly 
WHERE hour_bucket = (SELECT max(hour_bucket) FROM production_hourly) 
AND alert_triggered = true;

-- Step 2: For each (pipeline, metric), check outbox for cooldown
SELECT count(*) FROM successbrian_outbox 
WHERE agent = 'altair' 
AND message_text LIKE '%{pipeline}%{metric}%' 
AND message_text LIKE '%PRODUCTION ALERT%' 
AND created_at > NOW() - INTERVAL '6 hours';
```

If count = 0, cooldown is EXPIRED → escalate allowed.
If count > 0, cooldown is ACTIVE → execute diagnostics only, suppress escalation.

## Sep 20 2026 Example
| Pipeline | Metric | Latest Value | Target | Outbox 6h? | Action |
|---|---|---|---|---|---|
| email_engagement | emails_sent_hour | 0.0 | 100.0 | Yes (02:06) | Skip |
| email_engagement | email_engagement_hour | 0.0 | 5.0 | Yes (02:06) | Skip |
| vera_enricher | vera_throughput | 0.0 | 100.0 | Yes (02:06) | Skip |
| revenue | revenue_hour | 0.0 | 6.85 | **No** | **Escalate + fix** |
| revenue | deals_sold_24h | 0.0 | 1.0 | Yes (02:51) | Skip |
| revenue | revenue_day | 0.0 | 164.0 | Yes (02:51) | Skip |
| revenue | flip_deals_24h | 0.0 | 5.0 | Yes (02:51) | Skip |
| oliabo_leads | leads_produced_hour | 12.0 | 45.0 | Yes (02:06) | Skip |
| oliabo_leads | leads_with_email_hour | 12.0 | 40.0 | Yes (02:06) | Skip |

revenue.revenue_hour was the ONLY metric with expired cooldown → escalate + run check_revenue_pipeline diagnostic.

## Outbox Query Pattern
The cooldown check pattern uses SQL-native intervals (never Python UTC datetimes):
```sql
SELECT message_text, created_at FROM successbrian_outbox 
WHERE agent = 'altair' 
AND message_text LIKE '%{pipeline}%{metric}%' 
AND message_text LIKE '%PRODUCTION ALERT%' 
AND created_at > NOW() - INTERVAL '6 hours' 
ORDER BY created_at DESC;
```

## Escalation Import Pattern (Cron Mode)
When dry-run returns "No active alerts" but cooldowns have expired, import escalation functions directly via terminal:
```bash
cd /home/successbrian/.hermes/scripts && python3 -c "
import psycopg2, sys
sys.path.insert(0, '.')
exec(open('production_reactions.py').read().split('def react_to_alert')[0])
conn = psycopg2.connect(host='/var/run/postgresql', user='successbrian', dbname='ecosystem_central')
cur = conn.cursor()
cur.execute('SELECT id, pipeline_name, metric_name, current_value, threshold_value, severity, message, suggested_action, triggered_at, goal_id FROM production_alerts WHERE resolved = false AND pipeline_name = \"revenue\" AND metric_name = \"revenue_hour\" ORDER BY triggered_at DESC LIMIT 1')
escalate_to_brian(conn, cur.fetchone())
conn.commit()
"
```
`escalate_to_brian()` internally calls `should_escalate_to_brian()` so it self-gates — expired metrics escalate, in-cooldown metrics silently skip.

## Key Finding
Outbox entries for different metrics within the same alert batch have slightly different timestamps (e.g., revenue_hour at 02:06 vs revenue_day at 02:51). This means cooldowns expire at different times per metric — checking per-metric outbox is essential. A blanket "all metrics escalated at time X" assumption is WRONG.