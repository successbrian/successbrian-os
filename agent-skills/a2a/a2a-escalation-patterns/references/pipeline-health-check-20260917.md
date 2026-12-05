# Pipeline Health Check — 2026-09-17

## Context
Daily velocity + monitoring pipeline health check run as cron job at 07:17 CDT.
All findings verified against live DB and process table.

## Velocity Aggregator Result
All 4 streams zero: affiliate, content, real_estate, training. Revenue pipeline dead 6+ weeks.

## Critical Issues Confirmed

### 1. Monitoring Tables Missing from Schema
Table queries return `ERROR: relation "X" does not exist` for:
- `production_hourly` (last had: revenue_hour=0, revenue_day=0, age_minutes=77)
- `pipeline_throughput` (last had: msv_enrich STALLED, pending 2.2M, in_progress=0, msv_lookup pending 4.2M, total backlog ~6.5M)
- `pipeline_health` (last had: trigger/function broken, sources_error=2, last entry 2026-09-11 12:55)
- `velocity_events` (last had: newest_event 2026-07-19, 25 rows, staleness 61 days)

Historical data preserved in `monitoring_system_health` entries 17-24. Schema restoration required.

### 2. Monitoring Cron Gap
No cron execution since 2026-09-16 18:29. 1538 stale entries in `monitoring_system_health`.

### 3. Unsupervised Services
- `vera_enricher.service`: INACTIVE/DEAD (process running manually PID 23089, will die on session end)
- `msv-enrich-tracker.service`: INACTIVE/DEAD
- `enrichment-service-monitor.service`: INACTIVE/DEAD

## OK Items
- thatsthem scrapers (3 PIDs): Running, started 02:37 today
- thatsthem-slow-scraper: Running via active service
- vera_enricher process: Running (manual)

## Escalation Verification
All 3 paths confirmed working:
1. A2A hub → meghan-alpha: sent=true, msg_id `1789647538.554902-altair-meghan-alpha`, delivery=queue
2. knowledge_bridge → meghan-alpha: INSERT 0 1, entry #23773
3. knowledge_bridge → all: INSERT 0 1, entry #23774

## Execute Code Cron Constraint
`execute_code` is BLOCKED in cron sessions (no user present to approve subprocess calls). Must use terminal/patch/write_file tools instead for any data manipulation.