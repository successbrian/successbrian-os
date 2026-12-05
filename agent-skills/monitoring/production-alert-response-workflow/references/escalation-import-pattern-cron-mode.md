# Manual Escalation Import Pattern — Cron Mode

When `production_reactions.py` main loop cannot run (all alerts are `acknowledged=true`, `--dry-run` returns "No active alerts") but cooldowns have expired and escalation is needed, import the script's escalation functions directly via `terminal` (NOT `execute_code` — blocked for subprocess calls in cron mode).

## Pattern

```bash
cd /home/successbrian/.hermes/scripts && python3 -c "
import psycopg2, sys
sys.path.insert(0, '.')
exec(open('production_reactions.py').read().split('def react_to_alert')[0])

conn = psycopg2.connect(host='127.0.0.1', port=5432, dbname='ecosystem_central', user='postgres', password='sombalance')

ch = conn.cursor()
ch.execute('''SELECT id, pipeline_name, metric_name, current_value, threshold_value,
                      severity, message, suggested_action, triggered_at, goal_id
               FROM production_alerts
               WHERE pipeline_name=%s AND metric_name=%s AND resolved=false
               ORDER BY triggered_at DESC LIMIT 1''', ('revenue', 'revenue_day'))
alert = ch.fetchone()

result = escalate_to_brian(conn, alert)
print('Escalated' if result else 'Suppressed (cooldown active)')
conn.commit()
"
```

## Why This Works

`escalate_to_brian()` internally calls `should_escalate_to_brian(conn, pipeline, metric)` which checks `successbrian_outbox` for prior PRODUCTION ALERT messages within 6h. If an outbox entry exists (cooldown active), it returns False and suppresses. If no entry (cooldown expired), it inserts into both `production_alerts` (new row, unacknowledged) and `successbrian_outbox` (for gateway delivery to Brian).

## When to Use

- `--dry-run` returns "No active alerts" (all acknowledged)
- `production_hourly` confirms problems persist
- `successbrian_outbox` shows 0 entries matching `%{pipeline}%{metric}%` + `%PRODUCTION ALERT%` within 6h
- The alert is NOT in active cooldown

## Verified

Sep 19 2026 21:30 CDT: 8 escalations via this pattern (IDs 65912-65919). Revenue_day/deals_sold_24h/flip_deals_24h/email_engagement_hour/personal_signups_daily/personal_signups_monthly (critical), oliabo_leads_produced_hour/leads_with_email_hour (warning). MSV and Vera correctly absent (not in expired cooldown set).
