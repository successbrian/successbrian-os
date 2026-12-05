# Double-Entry Financial System

Built August 1, 2026. Adapted from Firefly III (24K stars) open-source accounting patterns.

## Architecture

```
transaction_journals (the "journal entry")
    ├── type: income | expense | transfer | opening_balance
    ├── date, description, currency
    └── transactions (always 2+ per journal, sum must = 0)
            ├── account_id → dealsdesk.accounts
            ├── amount: positive = DEBIT, negative = CREDIT
            └── reconciled boolean
```

## Convention
- **Asset/Expense accounts**: positive amounts (DEBIT)
- **Revenue accounts**: negative amounts (CREDIT)
- **Invariant**: SUM(amount) for all transactions in a journal = 0

## Accounts (17 seeded)
- 1 checking, 1 reserve, 10 revenue streams, 5 expense categories
- Revenue streams match the 10 income streams (Gaming Builds, AI Appliances, etc.)
- `virtual_balance` on accounts = mental reserve (committed but not yet settled)

## Key Tables
- `dealsdesk.accounts` — chart of accounts
- `dealsdesk.transaction_journals` — the journal entry
- `dealsdesk.transactions` — the legs (FK to journal + account)
- `dealsdesk.budgets` — monthly budget with amount + period
- `dealsdesk.stream_revenue` — per-stream P&L with computed net_profit
- `dealsdesk.cashflow` — view showing running balance

## Example: $800 Gaming Build Sale
```
Journal: income, "Sold gaming build"
  Revenue - Gaming Builds: -800.00 (CREDIT)
  Expense - eBay Fees:      +106.00 (DEBIT, 13.25%)
  Expense - COGS:           +350.00 (DEBIT)
  Checking:                 +344.00 (DEBIT, net deposit)
  Sum: 0.00 ✓
```

## Budget vs Actual
- `dealsdesk.ecosystem_budget` — monthly_limit, spent_this_month
- Updated via `record_verification()` and manual journal entries
- August 2026: $1,600 limit, $495.24 spent, $1,104.76 remaining

## Source Pattern
Firefly III (firefly-iii/firefly-iii, 24K stars, LGPL). Studied their migration files and model code. Key steal: sign convention over separate debit/credit columns, virtual balance, budget at transaction leg level.
