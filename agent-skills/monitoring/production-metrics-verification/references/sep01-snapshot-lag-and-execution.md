# Sep 1 2026 — Production Tracker Execution & Snapshot Lag

## Session Context
Cron run at 10:05:14 collected 29 metrics across 5 pipelines, fired 6 critical alerts. This reference documents the execution and verification patterns discovered during this cycle.

## Script Execution Behavior

| Context | Behavior | Duration |
|---------|----------|----------|
| Cron (scheduled) | Completes normally | ~30–40s |
| Manual terminal | Hangs indefinitely | >300s timeout |

**Do not run `production_tracker.py` manually for ad-hoc checks.** Query `production_hourly` and source tables directly instead.

## Snapshot Lag vs Live Truth

The 10:05 `hour_bucket` in `production_hourly` showed:
- `oliabo_leads.leads_produced_hour = 0`
- `oliabo_leads.leads_with_email_hour = 0`

Live DB query at 10:13 showed:
- `oliabo_leads.leads_produced_hour = 187`
- `oliabo_leads.leads_with_email_hour = 187`
- `oliabo_leads.leads_today = 1,615`

**Pattern**: `production_hourly` captures state at `hour_bucket`, but metric values can reflect partial writes or delayed aggregation. A 10:05 bucket may not include all rows written between 10:00–10:05.

## Multiple `oliabo_leads` Table Locations

| Location | Status | Notes |
|----------|--------|-------|
| `ecosystem_central.lead_scraper.oliabo_leads` | **Active** | Primary feed; has `created_at` |
| `lead_scraper.public.oliabo_leads` | Stale/empty | Legacy; do not query |
| `people_unified.lead_scraper.oliabo_leads` | Different schema | Uses `created_date`, not `created_at`; only query if `source LIKE '%search%'` |

## `production_alerts` Schema

| Column | Type | Notes |
|--------|------|-------|
| `pipeline_name` | text | |
| `metric_name` | text | |
| `current_value` | numeric | |
| `threshold_value` | numeric | |
| `direction` | text | |
| `severity` | text | |
| `message` | text | |
| `suggested_action` | text | |
| `goal_id` | integer | |
| `triggered_at` | timestamptz | **Not** `fired_at` |
| `acknowledged` | boolean | |
| `acknowledged_at` | timestamptz | |
| `resolved` | boolean | |
| `resolved_at` | timestamptz | |

## Verification Recipe (when alert looks wrong)

1. Query `production_hourly` for the metric window.
2. If value looks anomalous (e.g., sudden zero after hours of activity), query the **source table directly** with the same time window.
3. Only escalate to Brian if both layers agree on the failure.

## Live Queries Used This Session

```sql
-- Latest production_hourly entries
SELECT pipeline_name, metric_name, metric_value, on_track, alert_triggered, alert_severity, hour_bucket
FROM production_hourly
WHERE recorded_at >= NOW() - INTERVAL '2 hours'
ORDER BY pipeline_name, metric_name;

-- Active feed Oliabo leads (ecosystem_central)
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour';
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour' AND email IS NOT NULL;
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > CURRENT_DATE;

-- people_unified city-profile feed
SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > NOW() - INTERVAL '1 hour';
SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > NOW() - INTERVAL '1 hour' AND primary_email IS NOT NULL;

-- Revenue
SELECT count(*), coalesce(sum(revenue_usd), 0) FROM velocity_events WHERE timestamp > NOW() - INTERVAL '1 hour';

-- Pipeline throughput
SELECT pipeline_name, hourly_actual_last1h, daily_target, on_track FROM pipeline_throughput WHERE snapshot_at >= NOW() - INTERVAL '2 hours';

-- Signups
SELECT count(*) FROM oliabo_pipelines WHERE sponsor_account_id IS NULL AND enrolled_by_user_id = 2 AND enrolled_at > NOW() - INTERVAL '1 hour';
```

## 10:05 Alert Triage

| Alert | Snapshot | Live DB | Verdict |
|-------|----------|---------|---------|
| oliabo_leads.leads_produced_hour | 0 | 187 | Snapshot lag |
| oliabo_leads.leads_with_email_hour | 0 | 187 | Snapshot lag |
| oliabo_signups.personal_signups_hourly | 0 | 0 | Real (no signups) |
| msv_pipeline.msv_lookup_throughput | 639 | 639 | Real (23% of target) |
| revenue.revenue_hour | 0 | 0 | Real (no revenue events) |
| vera_enricher.vera_throughput | 0 | 0 | Real (no vera tasks) |
