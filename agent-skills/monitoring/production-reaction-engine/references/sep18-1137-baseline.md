# Production Baseline — Sep 18 11:37 CDT

## Confirmed State at Run Time

### DeepSeek Status
- **State**: DEPROVISIONED (`{"error":"KEY_NOT_FOUND"}`)
- **Impact**: Blocks ALL DeepSeek-dependent enrichment (MSV→Holehe→Social→Vera→Email→Identity chain)

### Production Metrics (latest production_hourly bucket: 2026-09-18 11:00:00-05)

| Metric | Value | Target | alert_triggered | Status |
|--------|-------|--------|-----------------|--------|
| email_engagement.email_engagement_hour | 0.0 | 5.0 | t | Active failure |
| email_engagement.emails_sent_hour | 0.0 | 100.0 | t | Active failure |
| revenue.revenue_hour | 0.0 | 6.85 | t | Active failure (7+ days) |
| vera_enricher.vera_throughput | 57.0 | 100.0 | t | Improved from 0; hard-stopped |
| oliabo_leads.leads_with_email_hour | 12.0 | 40.0 | t | Below target |
| oliabo_leads.leads_produced_hour | 12.0 | 45.0 | t | Below target |
| msv_pipeline.msv_enrich_throughput | 1134.0 | 1250.0 | f | On track |

### Cooldown Status (as of 11:37 CDT)
All outbox entries still within 6h window:
- `revenue.revenue_hour`: last escalation 07:20 CDT (4.3h ago) — ACTIVE
- All others: last escalation 05:50 CDT (5.8h ago) — ACTIVE
- None expired. No escalation possible until next 6h window opens.

### Fix Availability
| Metric | Fix Function | Type | Blocker |
|--------|-------------|------|---------|
| revenue.revenue_hour | check_revenue_pipeline | Diagnostic-only | Returns False; no repair path |
| email_engagement.emails_sent_hour | check_email_pipeline | Diagnostic-only | DeepSeek hard-stop |
| email_engagement.email_engagement_hour | check_email_pipeline | Diagnostic-only | DeepSeek hard-stop |
| oliabo_leads.leads_with_email_hour | check_email_pipeline | Diagnostic-only | DeepSeek hard-stop |
| oliabo_leads.leads_produced_hour | check_oliabo_scrapers | Diagnostic-only | DeepSeek hard-stop |
| vera_enricher.vera_throughput | restart_vera_worker | Repairable | DeepSeek hard-stop |

**No non-diagnostic, DeepSeek-independent fix exists for any active alert.**

### Outcome
[SILENT] — no new fixable problem, no new escalation.
