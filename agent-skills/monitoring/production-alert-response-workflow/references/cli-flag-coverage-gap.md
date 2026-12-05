# CLI Flag Coverage Gap — production_reactions.py

Not all reaction map functions have corresponding `--fix-*` CLI flags.

## Functions WITH flags

| Flag | Functions |
|------|-----------|
| `--fix-msv` | restart_msv_lookup, restart_msv_enrich |
| `--fix-oliabo` | check_oliabo_scrapers |
| `--fix-vera` | restart_vera_worker |
| `--fix-holehe` | restart_holehe |
| `--fix-revenue` | check_revenue_pipeline |

## Functions WITHOUT standalone flags

| Function | Alerts it covers | How to invoke |
|----------|-----------------|---------------|
| check_email_pipeline | oliabo_leads.leads_with_email_hour, email_engagement.email_engagement_hour, email_engagement.emails_sent_hour | `python3 -c "import sys; sys.path.insert(0, '/home/agents/workspace'); from production_reactions import check_email_pipeline; check_email_pipeline()"` |
| check_oliabo_pipeline | oliabo_signups.personal_signups_hourly/daily/monthly | Same pattern |
| restart_msv_enrich | msv_pipeline.msv_enrich_completed_today, msv_pipeline.msv_enrich_24h | Only via --fix-msv (runs restart_msv_lookup + restart_msv_enrich together) |

Verified Sep 19 2026: check_email_pipeline required python3 -c invocation; --fix-email does not exist in the script.
