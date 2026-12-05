# Triple-Dotted Metric Names — Invisible Alerts

**Discovered:** Sep 18 2026 cron session (production_reactions.py --dry-run)

## Problem
Some `production_alerts` entries have `metric_name` with a triple-dotted format:
- `oliabo_leads.leads_produced_hour.leads_produced_hour`
- `revenue.revenue_hour.revenue_hour`
- `email_engagement.emails_sent_hour.emails_sent_hour`

The reaction map in `production_reactions.py` uses double-dotted keys (`oliabo_leads.leads_produced_hour`, `revenue.revenue_hour`, etc.). Triple-dotted entries fall through to **"No reaction defined"** — neither auto-fixed nor auto-escalated by the script.

## Detection
```sql
SELECT id, pipeline_name, metric_name FROM production_alerts
WHERE metric_name LIKE '%.%.%' AND resolved = false;
```

## Root Cause
Likely a double-insert or template bug in the alert generation code (`production_tracker.py` or cron wrapper) that appends the metric name twice. The double-dotted alert version (`revenue.revenue_hour`) IS processed correctly; the triple-dotted variant (`revenue.revenue_hour.revenue_hour`) is an orphan.

## Handling
When dry-run returns "No reaction defined" for alerts:
1. Check for triple-dotted metric names: `SELECT metric_name FROM production_alerts WHERE metric_name LIKE '%.%.%'`
2. Query the double-dotted version's alert state — it may be the actual processed alert (acknowledged, in cooldown)
3. If both exist: the double-dotted is the live one; the triple-dotted is a duplicate to suppress or fix
4. If only triple-dotted exists: manually escalate or fix per the reaction map for the corresponding double-dotted key

**Verified Sep 18 2026:** IDs 2291 (`revenue.revenue_hour.revenue_hour`) and 2292 (`email_engagement.emails_sent_hour.emails_sent_hour`) were UNACK alerts with no reaction defined, while the corresponding double-dotted alerts had already been escalated at 19:33-19:34 CDT (within 6h cooldown).
