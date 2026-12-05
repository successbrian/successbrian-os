# Production Tracker Lead Pipeline — Aug 31 2026

## What happened

Production tracker reported:
- `leads_produced_hour = 0.0` (target: 45.0) → CRITICAL alert
- `leads_with_email_hour = 0.0` (target: 40.0) → CRITICAL alert

Live DB query of `lead_scraper.oliabo_leads` confirmed: **0 new leads in the current window**. Last lead was Aug 30 @ 08:08 CDT (26+ hours silent).

## Key discovery: Two separate DBs, different pipelines

| DB | Table | Purpose | Last activity |
|----|-------|---------|---------------|
| `lead_scraper` (separate DB) | `oliabo_leads` | Scout output, raw discoveries | Aug 30 08:08 CDT (26h ago) |
| `lead_scraper` | `oliabo_edina_leads` | Edina-specific scout output | Stale |
| `ecosystem_central.public` | `lead` | Primary ingestion pipeline | Active (331/hr) |

The production tracker queries `lead_scraper.oliabo_leads` correctly — that table genuinely has 0 new leads in the current hour window. The alerts are accurate reflections of a stalled scout pipeline.

## Why this is confusing

`leads_total` shows 1,043,254 total leads and `leads_status_new` shows 15,302 — the pipeline has history. But `leads_produced_hour = 0` means no NEW leads arrived in the current 1-hour window. The scout layer has been silent since Aug 30 08:08.

## Diagnostic pattern for lead pipeline alerts

```sql
-- 1. Check the scout table the tracker actually reads (lead_scraper DB)
SELECT count(*), max(created_at) FROM lead_scraper.oliabo_leads;
-- Result: 1,043,254 total, last Aug 30 08:08 CDT = scout dead 26h

-- 2. Check the primary ingestion table (ecosystem_central.public)
SELECT pipeline, count(*), max(created_at)
FROM public.lead
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY pipeline;
-- Result: oliabo_* pipelines producing 331/hr = ingestion alive

-- 3. Check production_hourly directly
SELECT pipeline_name, metric_name, metric_value, hour_bucket, alert_triggered
FROM production_hourly
WHERE pipeline_name = 'oliabo_leads'
  AND metric_name IN ('leads_produced_hour','leads_with_email_hour')
ORDER BY hour_bucket DESC LIMIT 6;
```

## Schema map for lead tables

| Table | Database | Schema | Notes |
|-------|----------|--------|-------|
| `oliabo_leads` | `lead_scraper` | public | Scout raw output |
| `oliabo_edina_leads` | `lead_scraper` | public | Edina scout |
| `lead` | `ecosystem_central` | public | Primary ingestion |
| `production_hourly` | `ecosystem_central` | public | Metric snapshots |

**production_hourly column is `hour_bucket`, NOT `bucket`.**

## Alert duplication is expected behavior

`production_status.py --alerts` shows ALL historical alert rows (39 total). Each collection run that finds a critical metric creates new rows — no deduplication. This is correct: every missed window is a discrete event. The 6 alerts at 10:00 are 6 new rows, not 6 unique problems.

## Production tracker verification

```bash
# Run collection manually
python3 scripts/production_tracker.py

# Check what the tracker actually wrote
SELECT hour_bucket, pipeline_name, metric_name, metric_value
FROM production_hourly
WHERE hour_bucket = (SELECT MAX(hour_bucket) FROM production_hourly)
ORDER BY pipeline_name, metric_name;
```

## Bottom line

- Production tracker is **correct** — it reads `lead_scraper.oliabo_leads` and the data genuinely shows 0 for the current window
- The scout layer (oliabo_leads) stalled Aug 30 08:08 CDT
- The ingestion layer (public.lead) is healthy at 331/hr
- These are different pipeline stages — scout silence ≠ ingestion silence
- Fix: restart Oliabo city scout cron jobs (oliabo-lead profile)
