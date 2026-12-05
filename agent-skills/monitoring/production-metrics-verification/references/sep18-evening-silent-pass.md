# Sep 18 21:08 Production Tracker — Silent Pass (All Repeats)

## Run Summary
- Script: `production_tracker.py`
- Triggered: 2026-09-18 21:08:21 CDT (cron)
- Collected: 28 metrics across 6 pipelines
- Alerts fired: 7 (3 warning, 4 critical)
- New alert rows inserted: 0 (all deduplicated)

## Fired Alerts

| Pipeline | Metric | Value | Target | Severity | Existing Row ID |
|---|---|---|---|---|---|
| oliabo_leads | leads_produced_hour | 12.0 | 45.0 | warning | id 2294 (21:06) |
| oliabo_leads | leads_with_email_hour | 12.0 | 40.0 | warning | id 2295 (21:06) |
| msv_pipeline | msv_enrich_throughput | 624.0 | 1250.0 | warning | id 2296 (21:06) |
| revenue | revenue_hour | 0.0 | 6.85 | critical | id 2297 (21:06) |
| vera_enricher | vera_throughput | 0.0 | 100.0 | critical | id 2298 (21:06) |
| email_engagement | email_engagement_hour | 0.0 | 5.0 | critical | id 2299 (21:06) |
| email_engagement | emails_sent_hour | 0.0 | 100.0 | critical | id 2300 (21:06) |

## Dedup Verification Gate Results

**Pre-run unacknowledged production_alerts** (acknowledged=false, resolved=false): 7 rows — all 7 (pipeline, metric) pairs already covered.

**New critical alerts NOT represented by existing unacknowledged rows**: NONE

**Result**: [SILENT] — all 7 alerts were repeats of existing unacknowledged rows from 21:06:03 (4 minutes earlier).

## Key Observations

- All 4 critical alerts (revenue, vera, email_engagement, emails_sent) remain at zero — persistent systemic state, not new failures.
- `velocity_events` confirmed stale (last update 2026-07-19). Revenue collected from live sinks (flip_sales, sales_orders, content_revenue) instead.
- `personal_signups_hour` metric removed from tracker (target still exists in production_targets but no longer collected).
- 0 new rows inserted into production_alerts confirms the dedup gate works correctly when all alerts are in the same unacknowledged-unresolved state.

## Verification Query Used

```sql
SELECT pipeline_name, metric_name, current_value, threshold_value, severity,
       acknowledged, resolved, triggered_at
FROM production_alerts
WHERE acknowledged = false AND resolved = false
ORDER BY triggered_at DESC;
```

All 7 fired metrics had matching rows → no escalation → [SILENT].
