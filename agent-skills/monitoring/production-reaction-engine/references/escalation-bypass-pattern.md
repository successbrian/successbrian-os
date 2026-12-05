# Escalation Bypass Pattern — Manual Escalation When --fix-* Flags Don't Escalate

**Problem**: `production_reactions.py --fix-*` flags execute fix functions but do NOT trigger `escalate_to_brian()`. When cooldowns are expired on critical pipelines where fixes were attempted and ineffective, manual escalation is needed.

**When to use**: After running `--fix-*` flags during cron-empty-dry-run, check cooldowns. If expired AND fix was ineffective → escalate manually.

## Step 1: Check Cooldown

```python
import psycopg2
conn = psycopg2.connect(host='127.0.0.1', port=5432, dbname='ecosystem_central', user='postgres', password='sombalance')
ch = conn.cursor()

# For pipeline.X, metric.Y — pattern must include the dot separator
ch.execute("""
    SELECT COUNT(*) FROM successbrian_outbox
    WHERE agent = 'altair'
      AND message_text LIKE %s
      AND message_text LIKE %s
      AND created_at > NOW() - INTERVAL '6 hours'
""", (f'%{pipeline}.{metric}%', f'%PRODUCTION ALERT%{pipeline}.{metric}%'))
can_escalate = ch.fetchone()[0] == 0
conn.close()
```

**Pitfall**: LIKE patterns need the dot separator. `%revenue_hour%` won't match `revenue.revenue_hour` — use `%revenue.revenue_hour%`.

## Step 2: Insert Escalation (if can_escalate)

```python
import psycopg2
from datetime import datetime, timezone

conn = psycopg2.connect(host='127.0.0.1', port=5432, dbname='ecosystem_central', user='postgres', password='sombalance')
ch = conn.cursor()
now = datetime.now(timezone.utc)

# Insert unacknowledged alert (will trigger next run_reactions cycle)
ch.execute("""
    INSERT INTO production_alerts
        (pipeline_name, metric_name, current_value, threshold_value,
         direction, severity, message, suggested_action, goal_id,
         triggered_at, acknowledged, acknowledged_at)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,false,null)
    ON CONFLICT DO NOTHING
""", (pipeline, metric, current, threshold,
      'below', 'critical', f'ESCALATED: {message}',
      f'Auto-escalated: {message}', None, now))

# Insert outbox message (Brian notification via Telegram)
ch.execute("""
    INSERT INTO successbrian_outbox
        (agent, message_text, priority, telegram_chat_id)
    VALUES (%s, %s, %s, %s)
""", ('altair',
      f'PRODUCTION ALERT: {pipeline}.{metric} = {current} (target {threshold})\n{message}',
      1, 1116052367))
conn.commit()
conn.close()
```

## Step 3: Verify

- Confirm alert exists in `production_alerts` with `acknowledged=false`
- Confirm outbox message delivered (check `successbrian_outbox` within 1 minute)
- Next `run_reactions()` cycle will process the unacknowledged alert via `react_to_alert()`

## Pitfalls

- **Duplicate escalations**: Always check cooldown before inserting. The query counts by exact pipeline.metric pattern. Use ILIKE if case sensitivity is an issue.
- **Revenue cooldown**: Revenue has frequent escalations (every hour). Check `successbrian_outbox` for the most recent `revenue.revenue_hour` entry — if within 6h, suppress.
- **HUP PID mismatch**: `pgrep -f vera_enrich` may find a PID that already died. Verify PID is alive with `ps -p <PID>` before sending HUP. Fresh processes may respawn from a separate watcher.
