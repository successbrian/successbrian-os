# Production Tracking System — Aug 31 Session Notes

## System deployed
- `production_tracker.py` — hourly collection (cron `production-tracker-hourly` at 5 * * * *)
- `production_tracker.py --daily` — daily rollup (cron `production-tracker-daily` at 0 1 * * *)
- `production_reactions.py` — auto-reaction engine (cron `production-reactions` every 15 min, `*/15 * * * *`)
- Scripts live at `~/.hermes/scripts/` AND `~/.hermes/profiles/altair/scripts/`

## Tables created in ecosystem_central
```sql
CREATE TABLE production_targets (
    metric_name TEXT PRIMARY KEY,
    target_hourly NUMERIC,
    target_daily NUMERIC,
    pipeline_name TEXT,
    goal_id INTEGER,
    enabled BOOLEAN DEFAULT true
);

CREATE TABLE production_hourly (
    id SERIAL PRIMARY KEY,
    hour_bucket TIMESTAMPTZ,
    pipeline_name TEXT,
    metric_name TEXT,
    metric_value NUMERIC,
    target_hourly NUMERIC,
    attainment_pct NUMERIC,
    alert_status TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE production_daily (...);
CREATE TABLE production_alerts (...);
```

## Current live alerts (Aug 31, ~04:24 CDT)
1. CRITICAL: `oliabo_leads.leads_produced_hour = 0` (target 45) — oliabo_leads last entry Aug 30
2. CRITICAL: `oliabo_leads.leads_with_email_hour = 0` (target 40)
3. CRITICAL: `msv_pipeline.msv_lookup_throughput = 316` (target 2708/hr = 12%%)
4. CRITICAL: `revenue.revenue_hour = $0` (target $6.85)
5. CRITICAL: `revenue.revenue_day = $0` (target $164)
6. CRITICAL: `revenue.deals_sold_24h = 0` (target 1)
7. CRITICAL: `revenue.flips_day = 0` (target 5)
8. WARNING: `oliabo_leads.leads_total = 17755` (target 50000)

## Critical: revenue alerts are structural
- `velocity_events` table: 25 total rows, last entry July 11
- `deal_pipeline`: 0 rows with `actual_resale > 0`
- These revenue metrics will ALWAYS be zero until real revenue flows
- This is NOT a transient failure — do not waste time diagnosing revenue pipeline

## AnythingLLM API fix (Aug 31)
- Service reads from `server/storage/anythingllm.db` (NOT `storage/anythingllm.db`)
- Old API key `NN0RJwquJPBOFN48atuLR2banjJxz3E` was 32 chars — Prisma silent failure
- New key `ZKZXGXY-5GDM452-Q00E6KR-H61A1ZK` (31 chars) generated via uuid-apikey npm lib
- Port: 3000
- Upload endpoint: `POST /api/v1/document/upload` with `addToWorkspaces` form field
- Must restart service after DB key update (Prisma pool caches old key)
- Documentation pushed to workspace 8 (agent-ecosystem)

## Production reactions incident (04:24 CDT)
- The auto-reaction diagnostic output is HARDCODED — same strings ("graded: 2502, scrapped: 5042, sold: 0") regardless of live DB state
- Must query source tables directly before escalating any production_reactions output
- See "Production-Reaction Engine Anti-Patterns" section in ecosystem-monitoring SKILL.md (Pitfalls A-F)

## Scripts location
```
~/.hermes/profiles/altair/scripts/production_tracker.py     (source)
~/.hermes/profiles/altair/scripts/production_status.py
~/.hermes/profiles/altair/scripts/production_reactions.py
~/.hermes/scripts/                                         (copies, used by cron)
```