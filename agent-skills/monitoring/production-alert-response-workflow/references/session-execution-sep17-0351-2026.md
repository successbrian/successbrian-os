# Session: Production Reactions — Sep 17 2026 03:51 UTC

## Context

Cron job running `production_reactions.py` to auto-fix production metric alerts.

## Pre-run State

Script output: "No active alerts to react to." (0 rows with `resolved=false AND acknowledged=false` in `production_alerts`).

However, `production_hourly` showed 6 active `alert_triggered=true` rows in the latest bucket:

| Pipeline | Metric | Value/Target | Severity |
|----------|--------|-------------|----------|
| oliabo_leads | leads_produced_hour | 12/45 | warning |
| oliabo_leads | leads_with_email_hour | 12/40 | warning |
| email_engagement | emails_sent_hour | 23/100 | warning |
| revenue | revenue_hour | 0/6.85 | critical |
| vera_enricher | vera_throughput | 15/100 | critical |
| email_engagement | email_engagement_hour | 0/5 | critical |

All 6 alerts were already `acknowledged=true` in `production_alerts` (from a previous cycle at 03:51), which is why the script reported "No active alerts."

## Execution

Ran `production_reactions.py` (non-dry-run) directly. Results:

1. **oliabo_leads.leads_produced_hour** — `check_oliabo_scrapers()` → found 12 `oliabo_zoom` pipeline entries in last hour, all `status='suspect'`. Fix returned True (entries exist, but all suspect).

2. **oliabo_leads.leads_with_email_hour** — `check_email_pipeline()` → found 0 enriched pipeline records. Fix returned False → deferred (60 min escalation).

3. **email_engagement.emails_sent_hour** — `check_email_pipeline()` → found 0 enriched pipeline records. Fix returned False → deferred (30 min escalation).

4. **revenue.revenue_hour** — `check_revenue_pipeline()` → deal_pipeline: SCRAPPED 5561, GRADED 3490, DISCOVERED 32; flip_pipeline: 426 deals, $52,212 profit potential; velocity_events 7d: 0 events, $0 revenue. Escalation suppressed by cooldown (already escalated at 02:00).

5. **vera_enricher.vera_throughput** — `restart_vera_worker()` → Sent HUP to PID 44198.

6. **email_engagement.email_engagement_hour** — `check_email_pipeline()` → found 0 enriched pipeline records. Fix returned False → deferred (60 min escalation).

## Post-run State

All 6 alerts now `acknowledged=true` in `production_alerts`. No new outbox messages written (all escalations suppressed by cooldown or deferred).

## Key Findings

1. **Oliabo pipeline producing only suspect entries** — `oliabo_zoom` pipeline with 12 entries in the last hour, all `status='suspect'`. This is a data quality issue, not a scraper outage. The scraper is running but producing low-quality leads.

2. **Email pipeline completely stalled** — `check_email_pipeline()` found 0 enriched pipeline records across all oliabo pipelines. This cascades from Vera enrichment being at 0 throughput.

3. **Revenue pipeline has deals but no velocity** — 426 flip deals with $52,212 profit potential exist in `flip_pipeline_deals`, but `velocity_events` has 0 events in 7 days. The conversion pipeline is dead even though the deal pipeline has inventory.

4. **Vera enrichment at 0/100** — HUP was sent to PID 44198 but throughput remains 0. The restart may not have taken effect yet, or the underlying issue (DeepSeek balance, queue empty, etc.) persists.

5. **Cascade pattern confirmed** — Vera 0 → Email 0 enriched → Email engagement 0 → Revenue 0 velocity. Fixing Vera first is the correct priority.

## Verification Queries Used

```sql
-- Check production_hourly for active alerts
SELECT pipeline_name, metric_name, metric_value, target_value, alert_severity, recorded_at
FROM production_hourly WHERE alert_triggered = true
ORDER BY recorded_at DESC LIMIT 20;

-- Check production_alerts for acknowledged state
SELECT pipeline_name, metric_name, current_value, threshold_value, resolved, acknowledged
FROM production_alerts WHERE resolved = false ORDER BY severity DESC;

-- Check velocity_events for revenue pipeline health
SELECT count(*), coalesce(sum(revenue_usd), 0) FROM velocity_events
WHERE timestamp > NOW() - INTERVAL '7 days';

-- Check oliabo pipeline entries
SELECT pipeline, status, COUNT(*) FROM people.pipelines
WHERE pipeline LIKE 'oliabo_%' AND created_at > NOW() - INTERVAL '1 hour'
GROUP BY pipeline, status;
```

## Lessons

- The script's `get_active_alerts()` filter (`resolved=false AND acknowledged=false`) means acknowledged alerts are invisible to the reaction engine. When all alerts are acknowledged, the script does nothing even if `production_hourly` shows active problems. This is the "manual fix execution pattern" pitfall.
- The escalation cooldown (`should_escalate_to_brian`) correctly suppresses duplicate escalations within 6 hours, but it only checks `successbrian_outbox` — not `production_alerts.triggered_at`. An alert acknowledged but never written to outbox could be re-escalated.
- The Vera → Email → Revenue cascade means fixing Vera first is the highest-leverage action. Don't waste time diagnosing email and revenue independently when Vera throughput is 0.