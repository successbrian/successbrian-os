# Dry-Run Empty + Latest-Bucket Gate

Use this gate when `production_reactions.py --dry-run` prints `No active alerts to react to.`

## Decision rule

1. Treat the dry-run result as **no unacknowledged alert**, not proof that every underlying condition is healthy.
2. Query `production_alerts` for `resolved=false AND acknowledged=true`. These rows are workflow state, not automatic fix candidates.
3. For each candidate metric, read the newest `production_hourly` row by `hour_bucket` and require all of the following before a fix:
   - the metric has a defined reaction-map fix;
   - the alert is unacknowledged and unresolved, or an explicit operator has authorized action on the acknowledged row;
   - live DB state still shows the condition as active;
   - the latest row has `alert_triggered=true` when that column exists.

`alert_triggered=false` is a recovery/stale signal even when `metric_value` is numerically below the target. Do not restart or otherwise mutate a pipeline solely because the raw value is below target.

## SQL shape

```sql
WITH latest AS (
  SELECT DISTINCT ON (pipeline_name, metric_name)
         pipeline_name, metric_name, metric_value, target_value,
         alert_triggered, alert_severity, hour_bucket, recorded_at
  FROM production_hourly
  WHERE (pipeline_name, metric_name) IN (
    ('oliabo_leads','leads_with_email_hour'),
    ('msv_pipeline','msv_enrich_throughput'),
    ('revenue','revenue_hour'),
    ('vera_enricher','vera_throughput'),
    ('email_engagement','email_engagement_hour'),
    ('email_engagement','emails_sent_hour')
  )
  ORDER BY pipeline_name, metric_name, hour_bucket DESC
)
SELECT * FROM latest ORDER BY pipeline_name, metric_name;
```

## Interpretation

- `alert_triggered=true` + below target + unacknowledged unresolved alert: eligible for the normal reaction flow, subject to cooldown, root-cause dedup, and dependency hard-stops.
- `alert_triggered=false`: suppress action; the tracker did not classify the latest bucket as an active alert.
- `acknowledged=true AND resolved=false` with no unacknowledged row: do not execute a fix from the reaction engine. Verify, deduplicate, and report only a genuine delta.
- If DeepSeek-dependent enrichment is involved and the balance/key check reports missing key, negative balance, DEPROVISIONED, HTTP 401, or HTTP 402, skip enrichment restarts and follow the hard-stop procedure.

## Reporting

If no eligible unacknowledged alert remains and no fix or genuine new escalation was executed, return exactly `[SILENT]`. Never turn this gate into an all-green status report.
