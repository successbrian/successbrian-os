# Pre-run Script vs --dry-run Discrepancy — Sep 4 2026

## Situation

The pre-run diagnostic script reported 5 critical alerts:

| # | Alert | Metric | Value |
|---|-------|--------|-------|
| 1 | `oliabo_leads.leads_with_email_hour` | 0/40 | — |
| 2 | `revenue.revenue_hour` | 0/6.8 | — |
| 3 | `vera_enricher.vera_throughput` | 0/100 | — |
| 4 | `email_engagement.emails_sent_hour` | 0/100 | — |
| 5 | `email_engagement.email_engagement_hour` | 0/5 | — |

However, `production_reactions.py --dry-run` output: `"No active alerts to react to."`

## Root Cause

The pre-run script and the reaction engine query different filters in `production_alerts`:

- **Pre-run script**: Likely queries `WHERE resolved = false` — returns all unresolved alerts, regardless of `acknowledged` state
- **Reaction engine**: Strictly filters `WHERE resolved = false AND acknowledged = false` — only unacknowledged, unresolved alerts

Once an alert is acknowledged (`acknowledged = true`), it is correctly excluded from the auto-reaction queue until it resolves and re-triggers.

## Cron Job Implication

**Always trust `--dry-run` / `--alerts` over pre-run summary.** If `--dry-run` shows "No active alerts to react to" (0 rows with `ack=false`), respond with `[SILENT]` — no new reaction needed.

**Do not re-execute fixes or re-post escalations from a prior session** after a pre-run script, as this creates duplicate outbox rows and redundant process signals. After a pre-run, verify whether fixes were already applied (`SELECT ... FROM successbrian_outbox WHERE created_at > NOW() - INTERVAL '10 minutes'`) before taking additional action.

## Verification

After any pre-run script execution, confirm the actual alert state:

```sql
SELECT COUNT(*)
FROM production_alerts
WHERE resolved = false AND acknowledged = false;
```

If the count is 0, the reaction engine correctly finds no active alerts — even if a pre-run script previously reported alerts that have since been acknowledged.

## Session Outcome

This session: `[SILENT]` — no new fixable problem existed; all escalation windows were live; all cooldowns active; pre-script already executed appropriate fixes in a prior cycle.