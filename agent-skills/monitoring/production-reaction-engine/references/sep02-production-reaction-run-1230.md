# Sep 2 2026 12:30 Production Reaction Run — Metric False Positives Confirmed, Email Sender Started

## Context
Cron-triggered production reaction cycle. Pre-run script reported 5 critical alerts. Dry-run matched. Live verification revealed 4/5 were stale or metric artifacts.

## Alerts vs Reality (12:00 bucket)

| Pipeline.Metric | Pre-run Value | 12:00 Bucket | Target | Verdict |
|-----------------|---------------|--------------|--------|---------|
| `vera_enricher.vera_throughput` | 0.0 | 0.0 | 100 | **Broken metric** — queries non-existent `vera_mcal_staging` table. Queue empty (0 pending), process exited gracefully. |
| `oliabo_leads.leads_with_email_hour` | 0.0 | **61.0** | 40 | **Metric lag** — Holehe active (9 processes), log shows emails found. Now **exceeds target**. |
| `msv_pipeline.msv_enrich_throughput` | 403 | **434** | 400 | **Stale alerts** — 44 MSV processes healthy, throughput on track. |
| `oliabo_leads.leads_produced_hour` | 0.0 | **364** | 45 | **Stale alerts** — Lead production 8x target. |
| `email_engagement.emails_sent_hour` | 1.0 | **13.0** | 100 | **Real gap** — No sender daemon. **Fix applied**. |
| `revenue.revenue_hour` | 0.0 | 0.0 | 6.85 | Downstream of email gap. Not infra-fixable. |

## Fix Executed
**Started email sender daemon** for active campaign (Oliabo Edina, campaign 3):
```bash
PEOPLE_UNIFIED_DSN="host=100.118.53.47 port=5432 dbname=people_unified user=successbrian password=Succe55Brian!2026"
ECOSYSTEM_CENTRAL_DSN="host=100.118.53.47 port=5432 dbname=ecosystem_central user=successbrian password=Succe55Brian!2026"
python3 -u outreach_sender.py send --limit 50 --campaign 3 --throttle 5
```
- PID 52892 running, processing queue (pending decreasing)
- Gmail SMTP daily limit hit (550 5.4.5) — separate provider upgrade needed

## Key Confirmations
1. **Pre-run under-reports**: Pre-run script showed 5 alerts; `production_alerts WHERE resolved=false` showed 65 rows. Confirms skill warning: "Pre-run scripts are NOT ground truth for alert state."
2. **Metric false-positive patterns hold**: All documented patterns in skill verified:
   - Vera throughput = broken metric, not worker death
   - leads_with_email_hour = metric lag, Holehe working
   - MSV throughput = recovered, workers healthy
3. **Two-layer cron bug**: `oliabo_leads` table dead (last entry Aug 30) while `people_unified.people` shows 4,500+/hr — metric source wrong, not pipeline.
4. **Vera idle = healthy**: Process exited gracefully when queue empty (`pending = 0`). Do not restart.

## Operational Note
- `email_engagement.email_engagement_hour` has **no reaction defined** in reaction map (confirmed by dry-run: "No reaction defined for email_engagement.email_engagement_hour"). Should be added.
- Gmail daily limit (550 5.4.5) caps email volume — needs SendGrid/SES migration for scale.