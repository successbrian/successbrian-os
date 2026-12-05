# Production Reactions Script Reference

The `production_reactions.py` script is located at `/home/successbrian/.hermes/scripts/production_reactions.py`.

## Usage

```
python3 production_reactions.py [--dry-run] [--alerts] [--fix-msv] [--fix-oliabo] [--fix-vera] [--fix-holehe] [--fix-revenue]
```

## Flags

- `--dry-run`: Show what would be done without executing fixes or escalations.
- `--alerts`: Show active alerts and their associated reactions without executing anything.
- `--fix-msv`: Immediately restart msv_scraper.py and msv_enrich worker processes.
- `--fix-oliabo`: Check oliabo scraper status via people_unified pipeline feed.
- `--fix-vera`: Immediately restart vera_enrich worker.
- `--fix-holehe`: Immediately restart holehe worker (via kill -HUP or systemctl).
- `--fix-revenue`: Diagnose revenue pipeline by querying deal_pipeline, flip_pipeline_deals, and velocity_events.

## Reaction Map

The script maps alerts to fix functions as follows:

- `msv_pipeline.msv_enrich_throughput` → restart_msv_lookup (restart msv_scraper.py)
- `msv_pipeline.msv_enrich_completed_today` → restart_msv_enrich
- `msv_pipeline.msv_enrich_24h` → restart_msv_enrich
- `oliabo_leads.leads_produced_hour` → check_oliabo_scrapers
- `oliabo_leads.leads_with_email_hour` → check_email_pipeline
- `revenue.revenue_hour` → check_revenue_pipeline
- `revenue.revenue_day` → check_revenue_pipeline
- `revenue.flip_deals_24h` → check_revenue_pipeline
- `revenue.deals_sold_24h` → check_revenue_pipeline
- `vera_enricher.vera_throughput` → restart_vera_worker
- `vera_enricher.backlog` → restart_vera_worker
- `email_engagement.emails_sent_hour` → check_email_pipeline
- `email_engagement.email_engagement_hour` → check_email_pipeline
- `oliabo_signups.personal_signups_daily` → check_oliabo_pipeline
- `oliabo_signups.personal_signups_monthly` → check_oliabo_pipeline

## Alert Acknowledgement and Escalation

After attempting a fix, the script acknowledges the alert. If the fix does not resolve the issue within a specified time (default 60 minutes for most alerts, 0 for revenue alerts), the script will escalate to Brian via the successbrian_outbox table (telegram chat ID 1116052367).

The script prevents duplicate escalations by checking for recent outbox messages for the same pipeline and metric within a 6-hour window.