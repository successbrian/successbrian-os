# Sep 18 07:23 Production Tracker Hourly Run

## Run Summary
- Script: `production_tracker.py`
- Triggered: 2026-09-18 07:23:00 CDT
- Collected: 28 metrics across 6 pipelines
- Alerts fired: 6 (2 warning, 4 critical)

## Fired Alerts

| Pipeline | Metric | Value | Target | Severity |
|---|---|---|---|---|
| oliabo_leads | leads_produced_hour | 12.0 | 45.0 | warning |
| oliabo_leads | leads_with_email_hour | 12.0 | 40.0 | warning |
| revenue | revenue_hour | 0.0 | 6.85 | critical |
| vera_enricher | vera_throughput | 0.0 | 100.0 | critical |
| email_engagement | email_engagement_hour | 0.0 | 5.0 | critical |
| email_engagement | emails_sent_hour | 0.0 | 100.0 | critical |

## Dedup Verification Gate Results

**Pre-run unacknowledged production_alerts** (acknowledged=false, resolved=false):
- Only 1 row: `revenue.revenue_hour` (id 2248, triggered 07:15:44)

**New critical alerts NOT represented by existing unacknowledged rows** (required reporting):
- `vera_enricher.vera_throughput` — last row (id 2245) was acknowledged at 07:15
- `email_engagement.email_engagement_hour` — last row (id 2246) was acknowledged at 07:15
- `email_engagement.emails_sent_hour` — last row (id 2247) was acknowledged at 07:15

**Repeat** (already had unacknowledged row):
- `revenue.revenue_hour` — id 2248, unacknowledged since 07:15:44

**Result**: 3 NEW critical alerts reported. Revenue.revenue_hour was a repeat.

## Notes
- `personal_signups_hourly` target still exists in `production_targets` (id 155) but is REMOVED from tracker output.
- velocity_events stale since 2026-07-19 — not used as revenue source (live sinks used instead).
