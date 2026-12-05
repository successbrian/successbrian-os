# Alert Pipeline Name Key Mismatch (Sep 18 2026)

## Problem

`production_reactions.py --dry-run` reports "No reaction defined" for active alerts even though the script's reaction map has defined entries for those exact metrics. Root cause: the `production_alerts.pipeline_name` field stores the full dotted path (e.g., `revenue.revenue_hour`) instead of just the pipeline segment (`revenue`).

## How the Key Mismatch Happens

In `react_to_alert()`, the lookup key is constructed as:
```python
key = f"{pipeline}.{metric}"  # pipeline = alert[1] (pipeline_name), metric = alert[2] (metric_name)
```

If `pipeline_name = "revenue.revenue_hour"` and `metric_name = "revenue_hour"`:
```
key = "revenue.revenue_hour.revenue_hour"  # 2 dots — MISS
```

But the reaction map expects:
```
key = "revenue.revenue_hour"  # 1 dot — HIT
```

## Detection

Query the alerts table and check for dots in `pipeline_name`:
```sql
SELECT id, pipeline_name, metric_name,
       length(pipeline_name) - length(replace(pipeline_name, '.', '')) AS dot_count
FROM production_alerts
WHERE resolved = false AND acknowledged = false;
```

Any row where `dot_count > 0` will produce a 2-dot key that misses the 1-dot reaction map.

## Workaround

When dry-run says "No reaction defined" for alerts that clearly correspond to known metrics (revenue, oliabo, email, etc.), check for this key mismatch. Execute the reaction map functions manually by matching on the metric name alone (e.g., `check_revenue_pipeline`, `check_oliabo_scrapers`, `check_email_pipeline`). Respect cooldowns per the standard protocol.

## Data Fix (requires Brian or schema owner)

The `pipeline_name` column should contain only the pipeline segment (e.g., `revenue`, `oliabo_leads`, `email_engagement`), not the full `pipeline.metric` path. A one-time SQL update to split the field would fix the mismatch permanently.

## Impact

This caused the Sep 18 ~19:35 CDT dry-run to show 3 active alerts (1 critical revenue, 1 critical email, 1 warning oliabo) but execute NO reactions because all 3 keys missed the reaction map. All 3 alerts were manually addressed via DB acknowledgment.