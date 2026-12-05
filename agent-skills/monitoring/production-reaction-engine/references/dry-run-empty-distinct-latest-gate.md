# Empty dry-run → distinct latest-bucket gate

Use this when `production_reactions.py --dry-run` prints `No active alerts to react to.` The dry-run only excludes unacknowledged alerts; acknowledged-but-unresolved refires can remain.

## Compact probe

```sql
WITH unresolved AS (
  SELECT DISTINCT ON (pipeline_name, metric_name)
         pipeline_name, metric_name, current_value, threshold_value,
         severity, triggered_at
  FROM production_alerts
  WHERE acknowledged = true AND resolved = false
  ORDER BY pipeline_name, metric_name, triggered_at DESC
),
latest AS (
  SELECT DISTINCT ON (pipeline_name, metric_name)
         pipeline_name, metric_name, metric_value, target_value,
         hour_bucket, alert_triggered, alert_severity
  FROM production_hourly
  ORDER BY pipeline_name, metric_name, hour_bucket DESC
)
SELECT u.pipeline_name, u.metric_name, u.current_value, u.threshold_value,
       u.severity, u.triggered_at, l.metric_value, l.target_value,
       l.hour_bucket, l.alert_triggered, l.alert_severity,
       EXISTS (
         SELECT 1
         FROM successbrian_outbox r
         WHERE r.agent = 'altair'
           AND r.created_at > NOW() - INTERVAL '6 hours'
           AND r.message_text LIKE '%' || u.pipeline_name || '%' || u.metric_name || '%'
           AND r.message_text LIKE '%PRODUCTION ALERT%' || u.pipeline_name || '.' || u.metric_name || '%'
       ) AS cooldown_active
FROM unresolved u
LEFT JOIN latest l USING (pipeline_name, metric_name)
ORDER BY u.pipeline_name, u.metric_name;
```

## Decision table

| Latest state | Cooldown | Action |
|---|---|---|
| `alert_triggered=false`, recovered value, or stale/old bucket | any | No fix or escalation; historical alert debt is stale |
| Current below-target value, `alert_triggered=true` | active | Suppress duplicate escalation; do not repeat a known root cause |
| Current below-target value, `alert_triggered=true`, real auto-fix, preconditions pass | expired | Execute the targeted fix, then re-check live state |
| Current below-target value, `alert_triggered=true`, diagnostic-only reaction | expired | Report/track the diagnosis; do not call it a fix |
| DeepSeek-dependent and key/balance/auth hard-stop | any | Skip worker restart; follow the DeepSeek hard-stop procedure |

## DeepSeek key-location check

`check-deepseek-balance.sh` may read a profile different from the active worker. Check both locations without printing secrets:

```bash
for f in /home/successbrian/.hermes/profiles/altair/.env \
         /home/successbrian/.hermes/profiles/real-estate-lead/.env; do
  if [ -f "$f" ] && grep -q '^DEEPSEEK_API_KEY=sk-' "$f"; then
    printf '%s: KEY_PRESENT\n' "$f"
  else
    printf '%s: KEY_ABSENT\n' "$f"
  fi
done
```

Interpret `KEY_NOT_FOUND` only after confirming which environment the worker actually uses. Never log key values.
