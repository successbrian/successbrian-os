# Sep 1 2026 — 14:00 Production Tracker Run: Email Metrics Bug + Stale pipeline_metrics

## Session Context
Cron run at 13:05 collected 29 metrics, fired 6 alerts. By 14:25 the tracker showed 67 metrics with 4 active alerts. This run uncovered two new false-positive patterns now documented as Patterns 15 and 16 in the skill body.

## Pattern 15: Email Metrics Extraction Bug

**Symptom**: `email_engagement` pipeline had zero metrics in `production_hourly` despite active email traffic (`people.email_tracking` shows 648K lifetime events, latest at 07:57).

**Root cause**: `production_tracker.py` line 639 extracted email metrics with wrong tuple indices:
```python
# BUGGY — IndexError, silently drops all email metrics
email_metrics = [(r[1], r[2], r[3], r[4]) for r in results if r[1] in (...)]

# FIXED — 4-element tuples: (metric_name, value, unit, is_rate)
email_metrics = [(r[0], r[1], r[2], r[3]) for r in results if r[0] in (...)]
```

**Verification** (ad-hoc script, passed):
- Buggy logic extracts 0 metrics from simulated 4-element tuples
- Fixed logic extracts all 4 email metrics correctly

**Fix applied**: Patched `production_tracker.py` line 639 in-session.

## Pattern 16: `pipeline_metrics` Stale Writer

**Symptom**: `msv_lookup_throughput = 395–552` (target 2708) and `vera_throughput = 0` (target 100). Workers are alive (32 MSV processes, Vera process running), but `pipeline_metrics` hadn't been updated since 08:28.

**Root cause**: `pipeline_metrics` is written by external scripts (`daily_lead_report.py`, `pipeline_watchdog_v2.py`), not by `production_tracker.py`. Those writer scripts were down or not running, so the table froze. The metric collector read stale values and reported them as current.

**Detection query**:
```sql
SELECT component, metric_name, MAX(measured_at) AS latest_write
FROM pipeline_metrics
WHERE component IN ('msv_scraper', 'vera_enricher')
GROUP BY 1,2;
-- If latest_write is hours old while workers are alive: writers are down.
```

**Fix direction**: Restart the writer scripts, not the workers.

## Alert Triage Summary (14:00 bucket)

| Alert | production_hourly | Live DB Truth | Verdict |
|-------|-------------------|---------------|---------|
| `oliabo_leads.leads_produced_hour` | 0 (stale 12:00/13:00 buckets) | 2,252 | False positive — stale alert from earlier zero-value buckets |
| `oliabo_leads.leads_with_email_hour` | 0 (stale 12:00/13:00 buckets) | 2,251 | False positive — same stale alert pattern |
| `oliabo_signups.personal_signups_hourly` | 0 | 0 | Real — `oliabo_pipelines` is empty; Brian has 0 tracked signups |
| `msv_pipeline.msv_lookup_throughput` | 552 | 552 (workers alive) | Real underperformance — 20% of target, backlog growing (397K pending) |
| `revenue.revenue_hour` | 0 | 0 | Real stall — `velocity_events` has 25 total events ($14,067 lifetime), last July 11 |
| `vera_enricher.vera_throughput` | 0 | 0 (queue exhausted) | Healthy idle — Vera process alive, `people.tasks` shows 0 pending vera_enrich tasks |

## Key Insight: Stale Alert Accumulation

`production_alerts` contained 20 unresolved rows at time of investigation. Many were duplicates from earlier zero-value buckets that had since recovered. Always check `production_hourly` for the **current** bucket before trusting alert state.

## Revenue Pipeline Status

Confirmed dead since 2026-07-11:
- `velocity_events`: 25 total rows, `max(timestamp) = 2026-07-11`
- `dealsdesk.transactions`: 8 rows, `max(created_at) = 2026-08-01`
- No new revenue events in 52 days

The `revenue_hour` metric is correctly reporting zero because `velocity_events` is the intended source and it is permanently stale (test fixture, not live).

## Verification Queries Used

```sql
-- Current production_hourly state
SELECT hour_bucket, pipeline_name, metric_name, metric_value, target_value, on_track
FROM production_hourly
WHERE hour_bucket = '2026-09-01 14:00:00-05'
ORDER BY pipeline_name, metric_name;

-- Active alert count
SELECT COUNT(*) FROM production_alerts WHERE resolved = false;

-- Oliabo leads (active feed)
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour';
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour' AND email IS NOT NULL;

-- people_unified search feed
SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > NOW() - INTERVAL '1 hour';

-- MSV worker count
SELECT count(*) FROM pipeline_metrics WHERE component = 'msv_scraper' AND metric_name = 'throughput' ORDER BY measured_at DESC LIMIT 1;

-- Vera task state
SELECT status, count(*) FROM people.tasks WHERE task_type = 'vera_enrich' GROUP BY 1;

-- Revenue events
SELECT count(*) as total_events, max(timestamp) as latest_event, sum(revenue_usd) as total_revenue FROM velocity_events;
```
