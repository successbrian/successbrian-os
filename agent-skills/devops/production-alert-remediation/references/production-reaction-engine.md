# Production Reaction Engine — Reference

## Script
`~/.hermes/scripts/production_reactions.py`

## Purpose
Auto-fix and escalation engine for production alerts. Runs every 15 minutes via cron.

## Reaction Map (Live)
| Pipeline.Metric | Fix Function | Escalate After | Description |
|-----------------|--------------|----------------|-------------|
| msv_pipeline.msv_enrich_throughput | restart_msv_lookup | 60 min | MSV write rate below target |
| msv_pipeline.msv_enrich_completed_today | restart_msv_enrich | 120 min | MSV daily write volume low |
| msv_pipeline.msv_enrich_24h | restart_msv_enrich | 120 min | MSV 24h write volume low |
| oliabo_leads.leads_produced_hour | check_oliabo_scrapers | 30 min | Oliabo leads not being produced |
| oliabo_leads.leads_with_email_hour | check_email_pipeline | 60 min | Email enrichment rate zero |
| revenue.revenue_hour | check_revenue_pipeline | 0 min (immediate) | Revenue at zero |
| revenue.revenue_day | check_revenue_pipeline | 0 min | Daily revenue at zero |
| revenue.flip_deals_24h | check_revenue_pipeline | 0 min | No flip deals found in 24h |
| revenue.deals_sold_24h | check_revenue_pipeline | 0 min | No deals sold in 24h |
| vera_enricher.vera_throughput | restart_vera_worker | 60 min | Vera enrichment throughput below target |
| vera_enricher.backlog | restart_vera_worker | 60 min | Vera enrichment backlog growing |
| email_engagement.emails_sent_hour | check_email_pipeline | 30 min | No emails being sent |
| email_engagement.email_engagement_hour | check_email_pipeline | 60 min | Email engagement (opens+clicks) at zero |
| oliabo_signups.personal_signups_daily | check_oliabo_pipeline | 60 min | Daily personal signups below target |
| oliabo_signups.personal_signups_monthly | check_oliabo_pipeline | 120 min | Monthly signups tracking below 30/month goal |

## Usage
```bash
python3 production_reactions.py              # Run all reactions
python3 production_reactions.py --dry-run    # Show what would be done
python3 production_reactions.py --alerts     # Show active alerts and reactions
python3 production_reactions.py --fix-msv    # Fix MSV pipeline immediately
python3 production_reactions.py --fix-oliabo # Fix Oliabo scrapers immediately
python3 production_reactions.py --fix-vera   # Fix Vera enrichment immediately
python3 production_reactions.py --fix-holehe # Fix Holehe immediately
python3 production_reactions.py --fix-revenue # Diagnose revenue pipeline
```

## Key Functions
- `get_active_alerts()`: Queries `ecosystem_central.production_alerts` for unresolved, unacknowledged alerts
- `react_to_alert()`: Dispatches fix, marks acknowledged, schedules escalation if fix fails
- `should_escalate_to_brian()`: 6-hour cooldown per (pipeline, metric) via `successbrian_outbox` pattern matching
- `escalate_to_brian()`: Inserts escalation alert + outbox message with `PRODUCTION ALERT:` prefix

## Cooldown Logic
The `should_escalate_to_brian()` function checks for BOTH patterns in `successbrian_outbox`:
1. `%{pipeline}%{metric}%`
2. `%PRODUCTION ALERT%{pipeline}.{metric}%`

Both must match within the cooldown window (default 6 hours) for escalation to be suppressed.

## Known Gap
The script filters alerts with `resolved=false AND acknowledged=false`. When ALL alerts are acknowledged-but-unresolved, the script reports "No active alerts to react to" even though underlying problems persist. See `references/production-reactions-manual-escalation-2026-09-18.md` for manual escalation workflow.

## Session Notes (2026-09-19)
Ran dry-run: no active alerts in `production_alerts` table. System stable. No fixes or escalations needed.