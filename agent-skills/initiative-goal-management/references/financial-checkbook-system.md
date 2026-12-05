# Financial Checkbook System — SBOS Multi-Checkbook Budget Architecture

## Overview

SBOS operates **12 independent checkbooks** via `money_flow_systems` — each a self-contained financial system with its own streams, budgets, gates, and balance tracking. This is the core revenue/expense tracking layer.

## The 12 Checkbooks (money_flow_systems)

| System Key | Name | Owner | Target/Mo | Status |
|------------|------|-------|-----------|--------|
| `hardware_ecosystem` | Hardware Ecosystem | dealsdesk | $10K | live |
| `ai_appliance_stack` | AI Appliance Stack | dealsdesk, meghan | $9K | live |
| `gotbackup_mlm` | GotBackup MLM | gotbackup | $3K | building |
| `oliabo_mlm` | Oliabo MLM | oliabo-lead | $3K | building |
| `affiliate_partnerships` | Affiliate Partnerships | monetization-specialist | $5K | live |
| `content_audience` | Content & Audience | monetization + content | $2K | live |
| `real_estate_investing` | Real Estate Investing | real-estate-lead | $5K | planned |
| `trading_desk` | Trading Desk | trading-desk | $2K | planned |
| `incubator` | Incubator | meghan | $0 | holding |
| `cryptostreemz_platform` | CryptoStreemz | cryptostreemz | $5K | pre-launch |
| `trafficstreemz_platform` | TrafficStreemz | trafficstreemz | $5K | pre-launch |
| `muncheye_intelligence` | MunchEye Intelligence | muncheye | $5K | planned |

## Core Tables

### money_flow (136+ transactions)
The transaction ledger. Key columns:
- `system` → money_flow_systems.system_key
- `stream_group` → money_flow_stream_groups.stream_group
- `transaction_type`: income, expense, profit, adjustment, commission, revenue, cost, fee
- `amount`: positive for income, negative for expense
- `category`: constrained to 120+ specific values per checkbook
- `stream_tier`: primary, secondary, support, pre-revenue

### stream_budgets (per-stream monthly budgets)
```sql
system_key, stream_group, monthly_budget, alert_threshold_pct, hard_limit, carryover
```
- **hard_limit = true**: Blocks transactions at 100% of budget
- **alert_threshold_pct**: Triggers alerts (default 80%)

### money_flow_gates (spending enforcement)
```sql
gate_key, gate_name, gate_type (hard_limit|soft_alert|approval_required),
threshold, unit, status, source_query, approver_agents
```
- Queries `money_flow` to enforce limits in real-time
- 6 gates active for crypto/HW/affiliate

### stream_balances (materialized view, auto-refresh)
```sql
system, stream_group, total_income, total_expenses, net_balance,
transaction_count, last_transaction_date, monthly_budget, budget_used_pct
```
- Refreshed via trigger on `money_flow` changes
- Real-time balances per stream

### crypto_tax_lots + crypto_disposals
FIFO cost basis tracking per exchange/symbol:
- Lots: buy, stake_reward, airdrop, mining, interest
- Disposals: short_term/long_term gain/loss with holding period
- Links to `money_flow` via `taxable_event_id`

### checkbook_transfers
Inter-checkbook allocations with approval workflow:
```sql
from_system, to_system, amount, rule_name, reason, status (pending/approved/executed/rejected)
```

## Your 4 Checkbooks — Active Stream Budgets

### Hardware/DealsDesk (hardware_ecosystem)
| Stream | Budget | Gate |
|--------|--------|------|
| hw_sourcing | $3,000/mo | hard_limit |
| hw_processing | $2,000/mo | hard_limit |
| hw_disposition | $1,000/mo | — |

### Affiliate Marketing (affiliate_partnerships)
| Stream | Budget | Gate |
|--------|--------|------|
| ap_evergreen | $1,500/mo | hard_limit |
| ap_launch | $1,000/mo | 80% alert |

### Crypto Trading (trading_desk)
| Stream | Budget | Gate |
|--------|--------|------|
| spot_pnl | $2,000/mo | hard_limit |
| futures_pnl | $1,000/mo | 90% alert |
| bot_fees | $200/mo | hard_limit |
| exchange_fees | $300/mo | hard_limit |
| staking_rewards | income | — |
| airdrop_income | income | — |
| loan_interest | income | — |

### Network Marketing (oliabo_mlm + gotbackup_mlm)
- oliabo: ob_personal, ob_team, ob_funnels, ob_ambassador
- gotbackup: gb_personal, gb_team, gb_leads
- Budgets not yet defined — use existing stream_groups

## Gates Enforced (6 Active)

| Gate | System | Stream | Type | Threshold | Approvers |
|------|--------|--------|------|-----------|-----------|
| hw_sourcing_hard_limit | hardware_ecosystem | hw_sourcing | hard_limit | $3,000 | — |
| hw_processing_hard_limit | hardware_ecosystem | hw_processing | hard_limit | $2,000 | — |
| ap_evergreen_hard_limit | affiliate_partnerships | ap_evergreen | hard_limit | $1,500 | — |
| crypto_spot_loss_limit | trading_desk | spot_pnl | hard_limit | $2,000 | — |
| crypto_futures_approval | trading_desk | futures_pnl | approval_required | $500 | trading-desk, altair |
| crypto_large_trade | trading_desk | (all) | approval_required | $1,000 | trading-desk, altair |

## Integration Points

### Financial Blockers → Money Flow
When `financial_blocker.funded = true`:
```sql
INSERT INTO money_flow (system, stream_group, transaction_type, amount, description, date)
VALUES ('hardware_ecosystem', 'hw_sourcing', 'expense', -5000, 'Node Echo RAM purchase', CURRENT_DATE);
```

### Initiative Budgets
`public.initiatives.budget_amount` = sum of financial_blockers for that initiative
Initiative 15: $6,380 (move $5K + VIP $195 + gas $75 + Node Echo $275 + infra $610 + rack $300)

### Webhook Gateway → Money Flow
DealsDesk webhook events (grade, vision, sale, pipeline) → `money_flow` transactions with:
- Revenue: `income` in appropriate checkbook
- Hardware purchase: `expense` in `hardware_ecosystem`
- Auto-categorized by `stream_group`

### Balance Dashboard
```sql
SELECT * FROM stream_balances WHERE system IN ('trading_desk','oliabo_mlm','gotbackup_mlm','affiliate_partnerships','hardware_ecosystem');
```

## Goals Added (Initiative 15)

| ID | Goal | Priority |
|----|------|----------|
| 1638 | Activate 4 Revenue Checkbooks | critical |
| 1639 | Define Crypto Trading Streams & Tax Tracking | high |
| 1640 | Per-Stream Budget Allocation & Spending Gates | high |
| 1641 | Real-Time Balance Views & Monthly Reporting | high |
| 1642 | Wire Financial Blockers → Money Flow Auto-Expense | medium |
| 1643 | Auto-Allocation Rules Between Checkbooks | medium |
| 1644 | Approval Workflows for Large Expenses | medium |
| 1645 | Unified Financial Dashboard | low |
| 1646 | Activate Crypto Trading Checkbook | high |
| 1647 | Activate Network Marketing Checkbook | high |
| 1648 | Activate Affiliate Marketing Checkbook | high |
| 1649 | Activate Hardware/DealsDesk Checkbook | high |
| 1650 | Build Balance Tracking Gateway | medium |

## Key Patterns for Agents

### Adding a transaction to a checkbook
```sql
INSERT INTO public.money_flow (
  transaction_type, category, amount, description, date,
  owning_agent, system, stream_group, stream_tier
) VALUES (
  'expense', 'hardware_pallet_sourcing', -500.00,
  'Pallet purchase: 10x DL380 G7',
  CURRENT_DATE, 'dealsdesk', 'hardware_ecosystem', 'hw_sourcing', 'primary'
);
```

### Checking budget before spend
```sql
SELECT 
  sb.monthly_budget,
  COALESCE(SUM(CASE WHEN mf.transaction_type = 'expense' THEN ABS(mf.amount) ELSE 0 END), 0) as spent,
  sb.monthly_budget - COALESCE(SUM(CASE WHEN mf.transaction_type = 'expense' THEN ABS(mf.amount) ELSE 0 END), 0) as remaining
FROM public.stream_budgets sb
LEFT JOIN public.money_flow mf 
  ON mf.system = sb.system_key AND mf.stream_group = sb.stream_group
  AND mf.date >= DATE_TRUNC('month', CURRENT_DATE)
WHERE sb.system_key = 'hardware_ecosystem' AND sb.stream_group = 'hw_sourcing'
GROUP BY sb.monthly_budget;
```

### Crypto tax lot creation
```sql
INSERT INTO public.crypto_tax_lots (
  exchange, symbol, lot_type, quantity, cost_basis_usd, cost_basis_per_unit,
  acquired_at, remaining_quantity, fees_usd, metadata
) VALUES (
  'binance', 'BTC', 'buy', 0.5, 25000.00, 50000.00,
  NOW(), 0.5, 50.00, '{"order_id": "12345"}'
);
```

### Inter-checkbook transfer
```sql
INSERT INTO public.checkbook_transfers (
  from_system, to_system, amount, rule_name, reason, initiated_by
) VALUES (
  'hardware_ecosystem', 'affiliate_partnerships', 1000.00,
  'profit_share_20pct', '20% of hardware profit to affiliate budget', 'auto_rule'
);
```

## Activation Checklist for Each Checkbook

1. [ ] Define all `stream_group` values in `money_flow_stream_groups`
2. [ ] Add `stream_budgets` rows with monthly_budget + hard_limit
3. [ ] Add `money_flow_gates` for hard limits + approval rules
4. [ ] Verify `stream_balances` MV refreshes on insert
5. [ ] Add crypto tax tables for trading_desk
6. [ ] Wire financial_blockers → money_flow for hardware purchases
7. [ ] Add webhook routes for revenue events (DealsDesk, affiliate callbacks)
8. [ ] Create n8n workflow for monthly budget vs actual report

## Related Files

- `references/financial-blockers.md` — Financial blocker tracking patterns
- `references/webhook-gateway-deployment.md` — SBOS Universal Webhook Gateway
- `references/hwq-n8n-boundary.md` — HWQ vs n8n task routing
- `sbos-financial-checkbook-plan.md` — Full session plan document