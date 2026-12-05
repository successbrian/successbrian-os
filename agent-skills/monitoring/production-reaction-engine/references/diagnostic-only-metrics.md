# Diagnostic-Only Metrics — No Repair Path

These metrics have critical alerts but their auto-fix functions return False without repairing. Even when all verification gates pass (cooldown expired, no DeepSeek hard-stop, latest bucket confirms live failure), there is NO executable fix.

## Catalog

| Metric | Fix Function | Why Diagnostic |
|--------|-------------|-----------------|
| oliabo_leads.leads_produced_hour | check_oliabo_scrapers | Cannot repair zero lead production |
| revenue.revenue_hour | check_revenue_pipeline | Cannot create deals |
| revenue.deals_sold_24h | check_revenue_pipeline | Same — needs real deal closures |
| revenue.flip_deals_24h | check_revenue_pipeline | Same |
| email_engagement.email_engagement_hour | check_email_pipeline | Blocked by DeepSeek hard-stop |
| email_engagement.emails_sent_hour | check_email_pipeline | Same |
| oliabo_signups.personal_signups_daily | check_oliabo_pipeline | Tracking issue, not pipeline failure |
| oliabo_signups.personal_signups_monthly | check_oliabo_pipeline | Same |

## When ALL candidates are diagnostic-only

If verification gate identifies alert_triggered=true metrics but every fix is diagnostic-only, return [SILENT]. No mutation eligible.

## When DeepSeek is DEPROVISIONED

ALL repairable auto-fixes are also blocked. → [SILENT] always correct in this state.