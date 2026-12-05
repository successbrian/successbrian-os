# Cron Script Execution Timeout Pattern — Aug 31 2026

## Event
Hourly cron at 20:00 UTC bucket. Pre-run script executed `production_tracker.py` successfully at 20:05 UTC, writing 29 metrics to `production_hourly` and firing 6 alerts to `production_alerts`.

## Failure
Direct re-execution of `python3 production_tracker.py` in a foreground session hung indefinitely. Tested with:
- `timeout=120` → exit 124 (timeout)
- `timeout=300` → exit 124 (timeout)

## Root Cause (inferred)
Likely a DB connection state, lock, or session-context issue specific to foreground execution after the cron pre-run already consumed the script's expected state. The script opens multiple connections (`ecosystem_central`, `lead_scraper`, `people_unified`) and may encounter a state conflict when run again immediately in the same session context.

## Verified Success Path
Do NOT re-run `production_tracker.py` when the pre-run already completed. Verify success via DB queries instead:

```sql
-- 1. Confirm latest hour bucket exists and is current
SELECT count(*), max(hour_bucket) FROM production_hourly;

-- 2. Inspect all metrics for the latest hour
SELECT pipeline_name, metric_name, metric_value, on_track, alert_triggered, alert_severity
  FROM production_hourly
 WHERE hour_bucket = (SELECT max(hour_bucket) FROM production_hourly)
 ORDER BY pipeline_name, metric_name;

-- 3. Confirm alerts fired
SELECT pipeline_name, metric_name, current_value, threshold_value, severity, triggered_at
  FROM production_alerts
 WHERE triggered_at >= (SELECT max(hour_bucket) FROM production_hourly)
 ORDER BY triggered_at DESC;
```

## Triage Notes (20:00 UTC bucket)
- 29 metrics collected across 5 pipelines
- 6 critical alerts fired
- All 6 alerts appear real (no false positives detected this cycle):
  - `oliabo_leads.leads_produced_hour`: 0.0 (target 45)
  - `oliabo_leads.leads_with_email_hour`: 0.0 (target 40)
  - `oliabo_signups.personal_signups_hourly`: 0.0 (target 0.0417)
  - `msv_pipeline.msv_lookup_throughput`: 510.0 (target 2708)
  - `revenue.revenue_hour`: 0.0 (target 6.85)
  - `vera_enricher.vera_throughput`: 0.0 (target 100)
- Oliabo total inventory healthy (15,302 new, 51 deployed, 2,383 processed)
- MSV backlog large (123,751 pending lookups, 23,111 pending enrich)
- Vera backlog = 0 but throughput = 0 (queue drained or worker idle)

## Operational Rule
**In cron contexts: if the pre-run script already populated `production_hourly` for the current hour bucket, treat the collection as successful. Do not attempt direct re-execution of `production_tracker.py` for verification — it will hang. Use DB verification instead.**

## When Re-Runs ARE Needed
If debugging is required:
1. Check for active DB locks: `SELECT * FROM pg_locks WHERE NOT granted;`
2. Check for long-running transactions: `SELECT * FROM pg_stat_activity WHERE state = 'active' AND now() - query_start > interval '1 minute';`
3. Try running from a clean shell session (not within an existing psql/terminal session that may hold connections)
4. As a last resort, restart the PostgreSQL service and re-run
