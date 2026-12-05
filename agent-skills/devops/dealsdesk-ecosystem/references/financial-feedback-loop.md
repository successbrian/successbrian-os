# Financial Feedback Loop — Implementation Details

## Architecture

The financial feedback loop connects deal settlement → profit reinvestment → upgrade funding in a closed cycle.

### Flow

```
Deal Settled (settle_deal_sale)
    ↓
Net Profit Calculated (actual_resale - acquisition_cost - fl_cogs)
    ↓
Reinvest Profit (reinvest_profit)
    ├── 40% → growth_upgrades envelope (monthly_amount +=)
    ├── 30% → working_capital envelope (monthly_amount +=)
    ├── 10% → liquidity_reserve envelope (monthly_amount +=)
    └── Record in deal_pipeline as reinvestment event
    ↓
Upgrade Funding Check (can_fund_upgrade)
    ├── Growth envelope realized_amount > 0?
    ├── Upgrade estimated_cost > 0?
    ├── Budget source = flip_revenue?
    └── Sufficient remaining balance?
    ↓
Fund Upgrade (update_upgrade_funding)
    ├── Transition planned → funded
    ├── Deduct from growth envelope (used_amount +=)
    └── Record in upgrade_expenses
```

### Key Tables

| Table | Role | Key Columns |
|-------|------|-------------|
| `deal_pipeline` | Settlement records | `actual_resale`, `fl_cogs`, `acquisition_cost`, `net_profit`, `status` |
| `budget_envelopes` | Envelope tracking | `monthly_amount`, `used_amount`, `remaining_amount` (GENERATED), `realized_amount` |
| `upgrade_goals` | Upgrade plan | `estimated_cost`, `status`, `funded_by_flip_revenue`, `budget_source` |
| `upgrade_expenses` | Expense ledger | `upgrade_id` (UUID → goal_id), `amount`, `vendor`, `expense_date` |

### Pitfalls

1. **remaining_amount is GENERATED** — never UPDATE it directly; modify monthly_amount or used_amount instead
2. **process_liquidation_event() trigger** — was broken referencing LIQUIDATED_SETTLED enum and non-existent columns; fixed to use SETTLED and correct column names
3. **upgrade_expenses.upgrade_id is UUID** — must use goal_id (UUID) from upgrade_goals, not id (integer)
4. **Reinvestment only triggers on positive profits** — negative net_profit (loss) skips reinvestment entirely