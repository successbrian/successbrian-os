# Sep 1 2026, 21:06 CT Run — Reaction Engine Diagnostic Fabrication

## Summary

`production_reactions.py` cron run at 21:06 CT fired 6 critical alerts. Script output contained fabricated diagnostic data:

- **"Leads created in last hour: 56"** — actual `lead_scraper.oliabo_leads` shows 0 new rows in last 24h (latest: 2026-08-30 08:08)
- **"No msv_lookup process found"** — actual `pgrep` shows 16+ MSV processes alive
- **"Enriched pipeline records: 0"** — no email enrichment table found in expected DB
- **vera_throughput = 0** — no reaction defined, alert skipped entirely

## Verified Actual State

| Alert | Script Claim | DB/Process Reality | Verdict |
|-------|-------------|-------------------|---------|
| oliabo_leads.leads_produced_hour | 56 leads/hr | 0 leads in 24h | **Fabricated diagnostic** |
| msv_pipeline.msv_lookup_throughput | "No process found" | 16+ processes alive | **False-negative restart** |
| oliabo_leads.leads_with_email_hour | 0 enriched | 0 new leads to enrich | **Real but secondary** |
| oliabo_signups.personal_signups_hourly | 0 signups | 0 enrollments in 7d | **Real pipeline stall** |
| revenue.revenue_hour | 0 revenue (suppressed) | 0 sold deals, 31d frozen pipeline | **Real, suppressed by cooldown** |
| vera_enricher.vera_throughput | 0 throughput | No reaction defined | **Real, no handler** |

## Key Finding

The reaction engine's diagnostic functions are themselves untrusted metrics. They suffer from the same false-positive patterns as the metric alerts (wrong tables, stale databases, missing handlers). The verification workflow in `production-metrics-verification` must be applied to the reaction engine's own output before using it for escalation decisions.

## Action Required

1. Fix `production_reactions.py` diagnostic queries to use ground-truth tables
2. Add `vera_enricher.vera_throughput` reaction handler
3. Fix MSV restart function's pgrep/systemctl logic
4. Verify all restart results before printing success
