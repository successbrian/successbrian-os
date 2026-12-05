# Velocity Aggregator Diagnostics

## When velocity_aggregator.py --daily returns all-zero streams

A successful run (exit 0) with all streams at $0.00 = **revenue pipeline is DEAD**. Do not confuse successful execution with healthy output.

## Diagnostic Checklist

1. **Check deals table**: `SELECT COUNT(*), COUNT(contact_ready), COUNT(bid_ready) FROM deals;` — if deals exist but still $0, the pipeline conversion is broken
2. **Check oliabo status**: If oliabo is DOWN (>24h), no leads flow → revenue stays zero
3. **Check DeepSeek API**: `curl -H "Authorization: Bearer $DEEPSEEK_API_KEY" https://api.deepseek.com/v1/models` — 401 = key rotated/expired or balance depleted
4. **Check content queue**: If 22+ items in draft status, content-to-lead pipeline is frozen
5. **Check kb backlogs**: Unread KB entries > 300 with no triage automation = systemic stall

## All-Zero Decision Matrix

| Streams Zero | Deals Status | Oliabo | Likely Cause |
|-------------|-------------|--------|-------------|
| All 4 | 6+ deals in pipeline | DOWN >14d | Oliabo outage blocks lead flow |
| All 4 | No deals | UP | Conversion funnel broken |
| All 4 | Mixed | DOWN | Dual failure — escalate immediately |
| All 4 | All closed_lost | UP | Pipeline exhausted — needs Brian decision |

## Escalation Threshold

If all streams zero for >48h → escalate to Brian via knowledge_bridge (meghan-alpha) + A2A-OUTBOX.md. This is a business-critical event requiring human decision.