# Sep 4 2026 — Hourly Production Collection Runs

## Collection Result (17:00 hour bucket)
- **28 metrics** written across 6 pipelines at 17:00 hour bucket (CDT)
- `personal_signups_hourly` — REMOVED (confirmed absent from output; only daily + monthly remain)
- **5 critical alerts** fired this hour

## Pipeline Sources (verified against production_tracker.py)
- **oliabo_leads**: `people_unified.people.pipelines WHERE pipeline LIKE 'oliabo_%'` — canonical feed
- **oliabo_signups**: `ecosystem_central.oliabo_pipelines` (personal signups only)
- **msv_pipeline**: `people_unified.people.people.msv_date` write rate — NOT `pipeline_metrics`
- **vera_enricher**: `people_unified.people.tasks WHERE task_type='vera_enrich'`
- **revenue**: `ecosystem_central.velocity_events.revenue_usd` + `flip_pipeline_deals.profit`
- **email_engagement**: `people_unified.people.email_tracking` (sent + opened/clicked events)

## 17:45 Run — 4 NEW Alerts, 1 Repeat (Sep 4 17:05–17:46 CDT)

A pre-run script collected metrics at 17:05–17:06 and fired 5 critical alerts. The production_reactions engine (or manual ack) acknowledged all 5 at 17:30:08. When the 17:45 hourly run executed:

```
production_tracker.py dedup check (lines 654-658):
  SELECT message, suggested_action FROM production_alerts
  WHERE pipeline_name = %s AND metric_name = %s
    AND acknowledged = false AND resolved = false
  ORDER BY triggered_at DESC LIMIT 1
```

| Pipeline.Metric | Has existing unacked+unresolved row? | NEW alert created? |
|---|---|---|
| oliabo_leads.leads_with_email_hour | NO (id=1329 was ack'd at 17:30) | YES (id=1333 @17:45:54) |
| revenue.revenue_hour | NO (id=1330 was ack'd at 17:30) | YES (id=1334 @17:45:55) |
| vera_enricher.vera_throughput | NO (id=1331 was ack'd at 17:30; value also changed 28→0) | YES (id=1335 @17:45:55) |
| email_engagement.email_engagement_hour | YES (id=1327 from 16:28, never ack'd) | NO — repeat |
| email_engagement.emails_sent_hour | NO (id=1332 was ack'd at 17:30) | YES (id=1336 @17:45:55) |

**Result**: 4 NEW critical alerts, 1 repeat. Per report-by-exception, the repeat (email_engagement.email_engagement_hour, id=1327, unacked since 16:28) is a known unacknowledged alert → not reported as new.

### Vera Throughput Value Drift

The pre-run script (17:05) showed `vera_enricher.vera_throughput = 28.0`, but the actual 17:45 run showed `0.0`. This is NOT the same alert row — the value dropped between runs, creating a new alert with a different current_value. The dedup logic keys on (pipeline_name, metric_name) only, not on current_value, so a value change still creates a fresh row if the old one was acknowledged.

## 19:24 Run — Full Repeat, [SILENT] (Sep 4 19:05–19:25 CDT)

A second production_tracker.py run at 19:24 (pre-run script collected at 19:05–19:06, actual run executed 19:24–19:25) fired the **same 5 critical alerts** as the 17:45 run, but with a key difference: **none had been acknowledged between the 19:06 pre-run and the 19:24 actual run.**

### Comparison: alerts from pre-run (19:06) vs actual run (19:24)

| Pipeline.Metric | Pre-run alert (19:06) | Acked before 19:24? | NEW alert created? | Verdict |
|---|---|---|---|---|
| oliabo_leads.leads_with_email_hour | #1345 @19:06:19 | NO | NO (existing unacked row) | repeat |
| revenue.revenue_hour | #1346 @19:06:19 | NO | NO (existing unacked row) | repeat |
| vera_enricher.vera_throughput | #1347 @19:06:19 | NO | NO (existing unacked row) | repeat |
| email_engagement.email_engagement_hour | #1327 @16:28:19 | NO | NO (existing unacked row) | repeat |
| email_engagement.emails_sent_hour | #1348 @19:06:19 | NO | NO (existing unacked row) | repeat |

### Script dedup behavior confirmed

The script's dedup check (lines 654–658) queries:
```sql
SELECT message, suggested_action FROM production_alerts
WHERE pipeline_name = %s AND metric_name = %s
  AND acknowledged = false AND resolved = false
ORDER BY triggered_at DESC LIMIT 1
```

Since all 5 metrics had existing rows with `acknowledged=false AND resolved=false`, the script correctly skipped inserting new alert rows. Production_alerts gained zero new rows from this run.

**Key lesson**: the difference between the 17:45 run (4 NEW alerts) and the 19:24 run (0 NEW alerts) is whether the pre-run alerts were acknowledged between runs. If acknowledged → new rows created. If not acknowledged → all repeats → [SILENT].

## Root Causes (all 5 alerts share persistent root causes)

Per Sep 2 MEMORY: vera_enricher down 48h+, revenue pipeline dead 48h+, email outreach shut ~28 days. The 4 newly re-fired alerts in the 17:45 run and all 5 repeats in the 19:24 run are re-confirmations of the same persistent conditions, not new incidents.