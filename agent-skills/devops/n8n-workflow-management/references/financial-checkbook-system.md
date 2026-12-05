# Financial Checkbook System (Multi-Checkbook Budgets)

## Tables Added
- `stream_budgets` — per-stream monthly budgets, alert thresholds, hard limits
- `money_flow_gates` — spending enforcement (hard_limit, soft_alert, approval_required)
- `stream_balances` (MV) — real-time income - expenses per stream, auto-refresh trigger
- `crypto_tax_lots` — FIFO cost basis tracking per coin/exchange
- `crypto_disposals` — taxable events, short/long-term gain/loss
- `checkbook_transfers` — inter-checkbook allocations with approval

## 4 Checkbooks with Budgets Active

| Checkbook | money_flow_system | Streams | Budgets |
|-----------|-------------------|---------|---------|
| Hardware/DealsDesk | hardware_ecosystem | hw_sourcing, hw_processing, hw_disposition | Hard limits |
| Affiliate Marketing | affiliate_partnerships | ap_evergreen, ap_launch | Hard limit + approval |
| Crypto Trading | trading_desk | spot_pnl, futures_pnl, bot_fees, exchange_fees | Hard limits + approval |
| Content Audience | content_audience | ca_platform_ads, ca_sponsorships, ca_seo_affiliate | Auto-boost 15% on performance |

## 6 Gates Enforced
- HW sourcing > $3K/month → hard block
- HW processing > $2K/month → hard block
- Affiliate evergreen > $1.5K/month → hard block
- Crypto spot loss > $2K/month → hard block
- Futures > $500 → approval (trading-desk, altair)
- Crypto trade > $1K → approval (trading-desk, altair)

## Budget Auto-Boost
- Content > 1K views + 3% engagement → stream budget +15%
- Runs every 6 hours via `cron_content_performance_budget()`