# Sep 2 2026 — Hourly Production Collection Run (03:00 CDT)

## Collection Result
- **30 metrics** written across 5 pipelines at 03:00 hour bucket
- `production_hourly` rows today: 153
- `production_daily` rollup: 63 rows upserted via CTE-based INSERT ... ON CONFLICT
- **6 new critical alerts** fired this hour
- Total unresolved alerts: 55 (all critical)

## Verified Working SQL Patterns

### Daily Rollup (upsert into production_daily)
```sql
INSERT INTO production_daily AS pd (
  pipeline_name, report_date, metric_name, daily_total, daily_rate,
  target_value, daily_target_rate, attainment_pct, on_track,
  alert_triggered, alert_severity, notes, recorded_at
)
WITH latest AS (
  SELECT pipeline_name, metric_name, metric_value, target_value, hour_bucket,
         ROW_NUMBER() OVER (PARTITION BY pipeline_name, metric_name ORDER BY hour_bucket DESC) AS rn
  FROM production_hourly
  WHERE hour_bucket >= CURRENT_DATE
),
sums AS (
  SELECT pipeline_name, metric_name,
         SUM(metric_value) AS daily_sum,
         MAX(target_value) AS target_value
  FROM production_hourly
  WHERE hour_bucket >= CURRENT_DATE
  GROUP BY pipeline_name, metric_name
)
SELECT
  l.pipeline_name, CURRENT_DATE, l.metric_name,
  COALESCE(s.daily_sum, l.metric_value)::numeric AS daily_total,
  l.metric_value AS daily_rate,
  l.target_value,
  (l.target_value * 24)::numeric AS daily_target_rate,
  CASE WHEN l.target_value > 0 THEN ROUND((COALESCE(s.daily_sum, l.metric_value) / (l.target_value * 24)) * 100, 2) ELSE NULL END AS attainment_pct,
  CASE WHEN l.target_value > 0 THEN (COALESCE(s.daily_sum, l.metric_value) >= l.target_value * 24) ELSE true END AS on_track,
  false AS alert_triggered, NULL::text AS alert_severity,
  'auto-rollup from production_hourly' AS notes, now()
FROM latest l
JOIN sums s USING (pipeline_name, metric_name)
WHERE l.rn = 1
ON CONFLICT (pipeline_name, report_date, metric_name) DO UPDATE SET
  daily_total = EXCLUDED.daily_total, daily_rate = EXCLUDED.daily_rate,
  target_value = EXCLUDED.target_value, daily_target_rate = EXCLUDED.daily_target_rate,
  attainment_pct = EXCLUDED.attainment_pct, on_track = EXCLUDED.on_track,
  recorded_at = now();
```

**Permission requirement**: `production_daily` requires `memory_writer` or `postgres` role. `successbrian` has read-only access.
```bash
# Working write pattern via localhost TCP + PGPASSWORD
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U memory_writer -d ecosystem_central -f daily_rollup.sql
```

### Read-only Queries (successbrian via Tailscale)
```bash
unset PGPASSWORD && psql -h 100.118.53.47 -U successbrian -d ecosystem_central -c "SELECT ..."
```

**Critical**: `unset PGPASSWORD` is required because `.pgpass` lacks `memory_writer` entry for the remote host. Setting `PGPASSWORD` explicitly overrides `.pgpass` and enables `memory_writer` writes via TCP.

## Alert Analysis: 3am Lull vs Dead Pipeline

| Pipeline | Metric | 03:00 Value | Assessment |
|----------|--------|-------------|------------|
| oliabo_leads | leads_produced_hour | 0.0 | **3am lull** — earlier hours produced 313 today, avg 517/hr when active |
| oliabo_leads | leads_with_email_hour | 0.0 | **3am lull** — 499 emails produced today |
| oliabo_signups | personal_signups_hourly | 0.0 | **Dead 2+ days** — daily/monthly also 0 |
| msv_pipeline | msv_lookup_throughput | 472 | **Degraded** — avg 650/hr today, 385/hr yesterday vs 2,708 target |
| revenue | revenue_hour | 0.0 | **Dead 2+ days** — daily also 0 |
| vera_enricher | vera_throughput | 0.0 | **Dead 48+ hrs** — backlog also 0 |

## Vera Daily/Hourly Data Discrepancy

`production_daily.vera_throughput = 80,658` for 2026-09-01, but every `production_hourly` bucket for that day shows 0. Either:
1. The daily rollup uses a different source than hourly collection
2. The daily value was manually entered and is stale
3. Hourly collection is under-reporting vera throughput

**Action**: Do not trust vera daily totals until source is verified.

## A2A Hub Inbox Issue

`GET http://100.118.196.66:18087/agent/altair/messages` returns `-32601 Not Found`.
`agents/list` works. Cron heartbeat cannot read altair inbox via this endpoint.
Needs hub API path fix or alternate inbox query method.

## Action Items Written to SBOS

6 items inserted into `public.action_items` (IDs 320–325):
- vera_throughput data discrepancy (urgent)
- vera_enricher pipeline dead 48+ hrs (urgent)
- Revenue pipeline dead 48+ hrs (urgent)
- Oliabo signups dead 2 days (this_week)
- MSV throughput degraded (this_week)
- A2A inbox endpoint broken (this_week)
