# Sep 17 18:00 CDT Mixed-State Verification

## Context
Cron production reaction check. Dry-run returned "No active alerts to react to." Live DB verification confirmed 823 acknowledged-but-unresolved alert rows (alert debt).

## Live State (2026-09-17 21:00 CDT hourly bucket)

### ON-TRACK (no action needed)
- `msv_pipeline.msv_enrich_throughput`: 1235/1250 (98.8%, on_track=true)
- `msv_pipeline.msv_enrich_completed_today`: 23831/30000 (on_track=true)
- `msv_pipeline.msv_enrich_24h`: 24522/30000 (on_track=true)

### STILL BROKEN (confirmed problems with defined auto-fixes)
- `revenue.revenue_hour`: 0/6.85 (critical, on_track=false, alert_triggered=true)
- `vera_enricher.vera_throughput`: 0/100 (critical, on_track=false)
- `email_engagement.email_engagement_hour`: 0/5 (critical, on_track=false)
- `email_engagement.emails_sent_hour`: 5/100 (critical, on_track=false)
- `oliabo_leads.leads_produced_hour`: 12/45 (warning, on_track=false)
- `oliabo_leads.leads_with_email_hour`: 12/40 (warning, on_track=false)

### Process State
- MSV scrapers: RUNNING (msv_scraper_v3.py PIDs 8656-27359, msv_scraper_firefox.py PID 7454, wildcard_workers PIDs 22161-26558)
- Vera enricher: NOT RUNNING (no vera_enrich process found)
- Oliabo/email pipelines: no dedicated process found in pgrep

## Key Insight: Scraper Health ≠ Enrichment Health

MSV scrapers are healthy (near-target throughput) but enrichment processing (DeepSeek-dependent) is dead. The scraper fleet writes raw data successfully, but downstream enrichment is blocked by DeepSeek DEPROVISIONED state. This is a useful separation: scraper health and enrichment health are independent failure domains.

## Outcome
[ SILENT ] — deep problems persist but are all under active cooldown. DeepSeek DEPROVISIONED hard stop blocks all DeepSeek-dependent fixes (vera, email, oliabo). Revenue is diagnostic-only (check_revenue_pipeline, no repair path). MSV is healthy. Nothing changed since last report.
