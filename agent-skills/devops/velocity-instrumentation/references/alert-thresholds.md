# Alert Thresholds — Velocity Instrumentation System

## Source

Defined in `velocity_schema.sql` via seed inserts into `velocity_alerts` table. Each row defines a threshold rule.

## Threshold Table

| Stream | Metric | Warning Threshold | Critical Threshold | Rationale |
|--------|--------|-------------------|-------------------|-----------|
| marketplace | deals_entered_week | < 5 | < 2 | Below 2 deals/week = pipeline stall |
| marketplace | buy_score_pass_rate | < 20% | < 10% | Buy Score ≥1.2 is qualified; <10% = grading broken |
| marketplace | avg_days_to_flip | > 21 | > 30 | 3 weeks healthy, 4+ weeks = capital trapped |
| marketplace | avg_profit_per_deal | < $50 | < $0 | Negative profit = losing on every flip |
| real_estate | leads_per_week | < 3 | < 1 | 3+ leads = active pipeline |
| real_estate | qualified_buyer_rate | < 30% | < 15% | 1 in 3 should qualify; lower = targeting off |
| affiliate | campaigns_per_week | < 2 | < 1 | Need 2+ active campaigns for volume |
| affiliate | conversion_rate | < 5% | < 2% | Industry avg 3-5%; <2% = offer/audience mismatch |
| content | posts_per_week | < 3 | < 1 | 3 posts = minimum cadence for SEO |
| content | traffic_per_post | < 100 | < 50 | <50 views = content not distributing |
| training | inference_requests_week | < 10 | < 3 | <3 requests = service not being used |
| training | revenue_per_inference | < $0.0001 | < $0.00005 | Below cost = subsidizing users |

## Severity Semantics

| Severity | Delivery | Response SLA |
|----------|----------|--------------|
| **critical** (🔴) | Immediate Telegram + logged | < 1 hour acknowledgment |
| **warning** (🟡) | Daily 9am CT digest | Same business day |

## Tuning Notes

**Current known issue:** Buy Score pass rate threshold triggers WARNING on streams that don't use Buy Score (affiliate, content, training). These streams will always show 0% pass rate.

**Fix options (choose one after 2-3 weeks real data):**
1. Set `buy_score_pass_rate` threshold to NULL for non-marketplace streams
2. Add stream-specific threshold rows (preferred)
3. Only evaluate Buy Score alert for `stream = 'marketplace'`

**Action:** Review after Week 2 of real data (Jul 25 deliberation).

## Manual Override

To acknowledge an alert:
```sql
UPDATE velocity_alerts
SET acknowledged = true, acknowledged_at = NOW(), acknowledged_by = 'altair'
WHERE id = <alert_id>;
```

To adjust threshold:
```sql
-- Update threshold for marketplace deals_entered warning
UPDATE velocity_alerts
SET threshold_value = 3
WHERE stream = 'marketplace' AND metric = 'deals_entered_week' AND severity = 'warning';
```

## Alert Message Format (Telegram)

```
🔴 CRITICAL | marketplace
Metric: avg_profit_per_deal
Current: -$62.50
Threshold: < $0
Week: 2026-W28 (Jul 6-12)
Action: Investigate grading — cost exceeds revenue on flips
```

```
🟡 WARNING | affiliate
Metric: conversion_rate
Current: 0.0%
Threshold: < 5%
Week: 2026-W28 (Jul 6-12)
Action: Review offer selection & traffic quality
```