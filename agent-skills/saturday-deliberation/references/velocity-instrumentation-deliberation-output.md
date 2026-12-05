---
source: Saturday Deliberation Session 8 (Jul 18, 2026)
tasks: Task 8 (Deal Flow Velocity Instrumentation), Task 9 (Revenue Ops Architecture)
consensus: 95% (Altair/DealsDesk/Oliabo-lead/Gamma)
---

# Velocity Instrumentation System — Deliberation Output

## Task 8: Deal Flow Velocity Instrumentation

**Question**: "We have zero measurement of deal flow velocity across ANY revenue stream. No deals/week, no pass rate, no days-to-flip, no profit/deal. How do we build a unified velocity instrumentation system?"

**Consensus (95%)**: Critical gap. Velocity instrumentation is the #1 blocker for all 5 revenue streams.

**Key Design Decisions**:
- **Single event stream** — One `velocity_events` table for all 5 streams (marketplace, real_estate, affiliate, content, training)
- **Unified aggregator** — One cron computes all metrics for all streams
- **PostgreSQL-first** — Zero log files; primary persistence in `ecosystem_central`
- **Telegram alerts** — Real-time alerting on threshold breaches
- **Weekly + Daily cadence** — Weekly (Sun 23:30 CT) for strategic, Daily (6:00 CT) for tactical

## Task 9: Revenue Ops Architecture

**Question**: "How should revenue operations be architected across the three execution nodes (Gamma/Revenue, Lyra/Infra, Altair/Opportunity)?"

**Consensus (95%)**: DealsDesk emits events → Assist-1 handles post-acquisition → Assist-2 measures → Gamma gets attributed P&L.

**Gamma's Evolution**: "Merge Assist-1 into DealsDesk → 'Deal Flow Engine'"

## Built Components (Session 8 Follow-up)

| Component | File | Lines | Status |
|-----------|------|-------|--------|
| Schema | `velocity_schema.sql` | 188 | ✅ Deployed |
| Emitter | `velocity_emitter.py` | 366+ | ✅ Complete |
| Aggregator | `velocity_aggregator.py` | ~200 | ✅ Cron'd |
| Dashboard | `velocity_dashboard.py` | 219 | ✅ Working |
| Telegram | `velocity_telegram.py` | 139 | ✅ Cron'd |
| Integration Test | `velocity_integration_test.py` | 195 | ✅ Passing |

## Cron Jobs Registered

| Job | Schedule | Purpose |
|-----|----------|---------|
| `velocity-weekly-aggregation` | `30 23 * * 0` (Sun 23:30 CT) | Weekly metrics + alert check |
| `velocity-daily-update` | `0 6 * * *` (Daily 6:00 CT) | Rolling 7-day metrics |
| `velocity-weekly-alerts` | `0 9 * * 1` (Mon 9:00 CT) | Weekly summary + alerts → Telegram |
| `velocity-daily-alerts` | `0 9 * * 2,3,4,5,6` (Tue-Sat 9:00 CT) | Intra-week alerts → Telegram |

## Alert Thresholds (Configured in `velocity_schema.sql`)

| Stream | Metric | Warning | Critical |
|--------|--------|---------|----------|
| marketplace | deals_entered_week | < 5 | < 2 |
| marketplace | buy_score_pass_rate | < 20% | < 10% |
| marketplace | avg_days_to_flip | > 21 | > 30 |
| marketplace | avg_profit_per_deal | < $50 | < $0 |
| real_estate | leads_per_week | < 3 | < 1 |
| real_estate | qualified_buyer_rate | < 30% | < 15% |
| affiliate | campaigns_per_week | < 2 | < 1 |
| affiliate | conversion_rate | < 5% | < 2% |
| content | posts_per_week | < 3 | < 1 |
| content | traffic_per_post | < 100 | < 50 |
| training | inference_requests_week | < 10 | < 3 |
| training | revenue_per_inference | < $0.0001 | < $0.00005 |

## Integration Test Results (Jul 6–12 Sample Week)

| Stream | Entered | Qualified | Acquired | Flipped | Revenue | Profit |
|--------|---------|-----------|----------|---------|---------|--------|
| marketplace | 7 | 5 (71%) | 3 | 2 | $430 | **–$125** ⚠️ |
| real_estate | 5 | 3 (60%) | 0 | 1 | $13,500 | +$13,500 ✅ |
| affiliate | 13 | 0 | 0 | 7 | $477 | +$477 ✅ |
| content | 9 | 0 | 0 | 4 | $533 | +$533 ✅ |
| training | 6 | 0 | 0 | 6 | $0.50 | +$0.38 ✅ |

**Alerts correctly triggered**:
- 🔴 4 CRITICAL: Marketplace negative profit per deal (–$62 to –$135)
- 🟡 9 WARNING: Buy Score pass rate = 0% for affiliate, content, training

## Emitter Signatures (Key for Agents)

```python
# Marketplace
emit_marketplace_listing(listing_id, title, source, asking_price, metadata, timestamp)
emit_marketplace_qualified(listing_id, buy_score, metadata, timestamp)
emit_marketplace_acquired(listing_id, purchase_price, metadata, timestamp)
emit_marketplace_flipped(listing_id, sale_price, days_held, metadata, timestamp)

# Real Estate
emit_real_estate_lead(lead_id, source, asking_price, metadata, timestamp)
emit_real_estate_buyer(lead_id, buyer_id, budget, criteria, metadata, timestamp)
emit_real_estate_closing(lead_id, buyer_id, sale_price, commission, metadata, timestamp)

# Affiliate
emit_affiliate_campaign(campaign_id, platform, offer_name, metadata, timestamp)
emit_affiliate_click(campaign_id, click_id, metadata, timestamp)
emit_affiliate_conversion(campaign_id, conversion_id, revenue_usd, metadata, timestamp)

# Content
emit_content_post(post_id, platform, title, metadata, timestamp)
emit_content_traffic(post_id, views, clicks, metadata, timestamp)
emit_content_affiliate_revenue(post_id, revenue_usd, metadata, timestamp)

# Training — POSITIONAL revenue/cost (not keyword!)
emit_training_inference_request(job_id, model, tokens_in, tokens_out, metadata, timestamp)
emit_training_revenue(job_id, revenue: float, cost: float, metadata, timestamp)
```

## Next Steps (Post-Deliberation)

1. **DealsDesk**: Integrate `emit_marketplace_*` calls into grading engine + flip logic
2. **Oliabo-lead / Real-estate-lead**: Wire `emit_real_estate_*` into lead pipeline
3. **Meghan-assist-1**: Add `emit_affiliate_*` to campaign tracker
4. **Blog Specialist / Meghan-assist-2**: Add `emit_content_*` to publishing pipeline
5. **Lyra**: Add `emit_training_*` to inference API wrapper
6. **Dashboard review**: Weekly Monday 9am with Gamma (via Telegram alert)

## Reference Files

- `/home/successbrian/velocity_schema.sql` — Full DDL + functions
- `/home/successbrian/velocity_emitter.py` — Unified emitter library
- `/home/successbrian/velocity_aggregator.py` — Weekly/daily aggregator
- `/home/successbrian/velocity_dashboard.py` — CLI dashboard
- `/home/successbrian/velocity_telegram.py` — Telegram alerts
- `/home/successbrian/velocity_integration_test.py` — End-to-end test