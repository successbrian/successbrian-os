# Hourly Collection Dedup Verification

When running `production_tracker.py` in a cron/no-user-present context, the script may log "Alerts fired: N" but insert 0 new rows into `production_alerts`. This is expected deduplication behavior, not a bug.

## Verification Query

To confirm whether alerts are NEW or duplicates after running the tracker:

```sql
SELECT count(*) FROM production_alerts
WHERE triggered_at >= '<script_run_time>';
```

- **0 rows** → all alerts were deduplicated (already tracked). Respond `[SILENT]`.
- **> 0 rows** → genuinely new alerts. Report them.

## Key Rule: Dedup is by Key, Not Value

The script checks `production_alerts` for existing rows where `(pipeline_name, metric_name)` are `acknowledged = false AND resolved = false`. If ANY such row exists for a given (pipeline, metric), no new row is inserted — even if the metric value changed between runs.

Example: `oliabo_leads.leads_produced_hour` going from 3→4 between runs still gets deduplicated because the existing unacknowledged row at value=3 covers the same key.

## Silent-Pass Reporting Protocol

In cron contexts (no user present), report ONLY on genuinely new critical alerts. If all alerts are duplicates of existing unacknowledged rows, respond with exactly `[SILENT]` — never re-list known alerts or emit "all systems nominal". Brian's standing order: duplicate alerts don't need his attention.

Confirmed Sep 16 2026 cron sessions:
- 07:30 run: 6 fired, 0 inserted, 6 existing unacknowledged
- 15:22 run: 5 fired, 0 inserted, 5 existing unacknowledged (from 15:17:39)
