# Cooldown False Positive Pitfall (Sep 15 2026)

## Problem
The DeepSeek DEPROVISIONED HARD STOP broadcast message in `successbrian_outbox` contains affected metric names in its "Affects:" section. The `should_escalate_to_brian()` pattern (`%PRODUCTION ALERT%{pipeline}.{metric}%`) also matches this broadcast, causing **false cooldown hits**.

## Example
Outbox message id=64807 (DeepSeek DEPROVISIONED HARD STOP) contains text like:
> "Affects: vera_enricher.vera_throughput (0/100, critical), email_engagement.email_engagement_hour (0/5, critical)..."

This matches `%PRODUCTION ALERT%email_engagement.email_engagement_hour%` as a FALSE cooldown hit. Without exclusion, 4 metrics appear COOLDOWN when they are actually EXPIRED.

## Correct Query (with exclusion)
```sql
SELECT pipeline_name, metric_name,
  CASE WHEN COUNT(*) FILTER (
    WHERE created_at >= NOW() - INTERVAL '6 hours'
      AND message_text NOT LIKE '%DeepSeek%'
  ) > 0 THEN 'IN_COOLDOWN' ELSE 'EXPIRED' END as cooldown_status
FROM successbrian_outbox
WHERE message_text LIKE '%PRODUCTION ALERT%'
  AND message_text ILIKE '%' || pipeline_name || '%' || metric_name || '%'
GROUP BY pipeline_name, metric_name;
```

## Comparison (Sep 15 2026 results)
| Metric | Naive check (WITH DeepSeek broadcast) | Correct check (EXCLUDING DeepSeek) |
|--------|---------------------------------------|-------------------------------------|
| email_engagement.email_engagement_hour | COOLDOWN (false hit at 18:47) | EXPIRED (last per-metric: Sep 5) |
| email_engagement.emails_sent_hour | COOLDOWN (false hit at 18:47) | EXPIRED (last per-metric: Sep 11) |
| oliabo_leads.leads_with_email_hour | COOLDOWN (false hit at 18:47) | EXPIRED (last per-metric: Sep 11) |
| vera_enricher.vera_throughput | COOLDOWN (false hit at 18:47) | EXPIRED (last per-metric: Sep 7) |
| revenue.revenue_hour | EXPIRED (no DeepSeek match) | EXPIRED (last per-metric: Sep 11) |

## Key Takeaway
The DeepSeek broadcast is a single outbox entry covering multiple affected metrics. It is NOT a per-metric escalation. Always filter it out when checking individual metric cooldown state.
