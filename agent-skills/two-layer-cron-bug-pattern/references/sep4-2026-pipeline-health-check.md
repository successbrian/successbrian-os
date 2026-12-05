# Sep 4 2026 Pipeline Health Check — Fleet-Wide Confirmation

## Session Summary
Ran comprehensive pipeline health check via cron job. Confirmed **two-layer cron bug pattern fleet-wide** with new specifics.

## Key Findings

### 1. Two-Layer Bug Pattern — CONFIRMED Across Fleet
- **Layer 1**: Scheduler dead despite healthy gateway + valid keys (`last_run_at` stale)
- **Layer 2**: Followup job queries wrong table (e.g., `lead_scraper.email_events` vs `people.email_tracking`)
- **Affected profiles**: vera, oliabo-edina, lyra, dealsdesk, real-estate-lead, oliabo-lead, oliabo-followup
- **Rule**: Any agent with "healthy but silent" cron MUST check BOTH layers

### 2. DeepSeek Balance Critical — Background Drain Confirmed
- Balance trend: 100.05 → 73.71 → 29.08 → 8.89 → 1.39 → $-0.35 (projected)
- **Burn rate**: ~$7.5/hr even during quiet windows (no search runs)
- **Manual top-up required**: platform.deepseek.com/account (CloudFront blocks automated checks)
- **Fallback chain degrading**: KiloCode free models returning 404/429

### 3. Service Health Patterns — "Dead but Expected"
Some services with `Restart=no` are **correctly dead** when queue is empty:
- `vera_enricher.service` — exits after 5 empty batches (by design)
- `gemini-enrichment` — retired
- `msv-enrich-tracker` — daily only
- `msv-throughput-check` — daily only
- **Diagnostic rule**: Before flagging service as failed, check task queue state. `inactive` may = functioning correctly.

### 4. Pipeline Metrics — Real-Time Visibility
Key tables in `ecosystem_central`:
- `pipeline_health` — hourly snapshots (new names/hr, sources_active, sources_error, alerts)
- `pipeline_metrics` — per-pipeline throughput (profiles/hr, lookups/hr, enrichments/hr)
- `pipeline_throughput` — MSV enrichment progress (processed, rate, hits, not found, CF)
- **Alert threshold**: `pipeline_health` shows 7-10 cron jobs in error continuously since Sep 2

### 5. hermes-gateway Auto-Restart Loop
- Root cause: `no-replace.conf` drop-in still contained `--replace` flag
- Same fix applied to oliabo-edina (Task #135) was NOT propagated
- **Systemic**: Fix propagation failure across gateway profiles

### 6. Hermes Cron vs Systemd Timer Conflict
- Cron job `pipeline-healthcheck` references missing `pipeline_healthcheck.py`
- Actual watchdog: `pipeline_watchdog.py` via systemd timer (every 15 min)
- **Resolution**: Disable Hermes cron job; systemd is correct mechanism

## Action Items Created
1. Fix hermes-gateway no-replace.conf (remove `--replace`) → restart from external shell
2. Disable Hermes cron job `pipeline-healthcheck` (id: 52b556c8469f)
3. Investigate 7-10 persistent cron job errors (since Sep 2)
4. people_enricher throughput decline: 174 → 54 enrichments/hr
5. Cross-gateway audit of all no-replace.conf drop-ins