# Production Tracker Full-Scan Timeout — 2026-09-01

## Symptom
`production_tracker.py` hung indefinitely during hourly metric collection. The script logged "Collecting hourly metrics..." and never completed within the 120s cron timeout.

## Root Cause
`collect_oliabo_leads()` ran three unbounded queries on `people_unified.people` (209M rows) using `WHERE source LIKE '%search%'` without any date filter:
- `SELECT count(*) FROM people.people WHERE source LIKE '%search%'` — total leads
- `SELECT status, count(*) FROM people.people WHERE source LIKE '%search%' GROUP BY status` — status breakdown
- `SELECT source, count(*) FROM people.people WHERE source LIKE '%search%' GROUP BY source LIMIT 5` — source breakdown

The leading wildcard `'%search%'` prevents use of the `idx_people_source` btree index. Postgres falls back to a sequential scan of all 209M rows. Measured time: **87.54s** for the total count alone. The script never reached the write phase.

## Fix
Removed the three expensive queries from `collect_oliabo_leads()`. The function now only runs time-bounded queries using the `idx_people_created_date` index:
- `created_date > NOW() - INTERVAL '1 hour'` — hourly leads
- `created_date > CURRENT_DATE` — daily leads
- `created_date > NOW() - INTERVAL '1 hour' AND primary_email IS NOT NULL` — hourly emails

These complete in **0.01–0.03s**.

## Trade-off
Lost `people_total`, `people_status_breakdown`, and `people_source_breakdown` from the `people_unified.people` source. These were merged into the `lead_scraper.oliabo_leads` totals. The `lead_scraper` source already provides total/status/source breakdowns; the `people_unified` source was redundant for these aggregates.

## Verification
Ran ad-hoc script `/tmp/hermes-verify-production-tracker.py`:
- `collect_oliabo_leads()` completed in **15.11s** (was hanging at 120s+)
- Metrics populated: 177 leads/hr, 177 with email/hr
- Confirmed unbounded query still takes 87.54s (removed from hot path)
- Confirmed time-bounded query takes 0.03s

Then ran `python3 production_tracker.py` successfully: **60 metrics across 6 pipelines in 56s**, with 6 critical alerts fired and written to `production_hourly`.

## Lesson
Any monitoring/collection script that queries a 100M+ row table must either:
1. Use a time-bounded filter on an indexed column, OR
2. Skip the aggregation entirely if it's not essential for alerting

Never add unbounded `COUNT(*)` or `GROUP BY` queries to hot-path collection code without first measuring their execution time on the production dataset.
