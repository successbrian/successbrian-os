# DealsDesk Financial System — Double-Entry Accounting
## Adapted from Firefly III — August 1, 2026

## Architecture (in dealsdesk schema, ecosystem_central)

### accounts — Chart of Accounts
17 accounts seeded: 1 checking, 1 reserve, 10 revenue streams (one per income stream), 5 expense accounts.

Account types: checking, savings, credit, revenue, expense, reserve, equity.

### transaction_journals — The Journal Entry
Every financial event creates one journal with type (income/expense/transfer/opening_balance), date, description, and optional linked_entity (flip, build, campaign).

### transactions — The Legs
Always 2+ per journal. Sign convention:
- **DEBIT accounts (assets, expenses): positive amounts**  
- **CREDIT accounts (revenue): negative amounts**
- **Sum per journal must equal 0.00**

### Verification: ZERO-SUM CHECK
```sql
SELECT SUM(amount) FROM dealsdesk.transactions WHERE journal_id = <id>;
-- Must return 0.00. Anything else is a booking error.
```

## Example: Sell a gaming build for $800

| Account | Amount | Side | Notes |
|---------|-------:|------|-------|
| Revenue - Gaming Builds | -800.00 | CREDIT | Sale price |
| Checking | 344.00 | DEBIT | Net cash in |
| Expense - COGS | 350.00 | DEBIT | Original cost |
| Expense - eBay Fees | 106.00 | DEBIT | 13.25% fees |
| **SUM** | **0.00** | ✓ | |

## Views
- `dealsdesk.cashflow` — running ledger ordered by date
- `dealsdesk.stream_revenue` — per-stream P&L with computed net_profit

## Budget Tracking
- `dealsdesk.budgets` — monthly caps (seeded: Aug 2026 at $1,600)
- `dealsdesk.ecosystem_budget` — global pool, spent_this_month tracking

## Pitfalls
- Never use floating point for money. NUMERIC(12,2) or store in cents/micros.
- Always verify zero-sum after every journal insert.
- Revenue accounts: negative = CREDIT (money in). Don't get the sign backwards.
- Test data was purged Aug 1. One real transaction seeded for verification.
