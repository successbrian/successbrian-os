# Double-Entry Financial System — Aug 1, 2026

## Source Pattern
Adapted from **Firefly III** (firefly-iii/firefly-iii, 24K stars, 10 years battle-tested). 
Studied their PHP/Laravel migrations, account type enums, and transaction models.

## Schema (dealsdesk schema, ecosystem_central)

### accounts (17 seeded)
```sql
id, name, type (checking/savings/credit/revenue/expense/reserve/equity), 
currency, virtual_balance, active, notes
```
Seeded with: Checking, Reserve, 10 revenue accounts (one per income stream), 5 expense accounts (COGS, Shipping, eBay Fees, Supplies, Software).

### transaction_journals
```sql
id, type (income/expense/transfer/opening_balance), date, description,
currency, linked_entity_type, linked_entity_id
```

### transactions
```sql
id, journal_id FK, account_id FK, amount (NUMERIC 12,2), reconciled, notes
```

### budgets
```sql
id, name, amount, period_start, period_end, category
```
August 2026: $1,600 ecosystem builds budget.

### stream_revenue
```sql
id, stream_id (1-10), stream_name, period, revenue, cogs, fees,
net_profit (GENERATED), deal_count, notes. UNIQUE(stream_id, period).
```

### cashflow VIEW
Running balance view joining journals→transactions→accounts.

## Sign Convention (CRITICAL)
**Debit accounts (assets, expenses): positive amounts**
**Credit accounts (revenue): negative amounts**
**Sum per journal MUST equal zero**

Example — $800 gaming build sale with $456 costs:
```
Revenue - Gaming Builds: -800.00 (CREDIT)
Expense - eBay Fees:       106.00 (DEBIT)
Expense - COGS:            350.00 (DEBIT)
Checking:                  344.00 (DEBIT)
                      SUM = 0.00 ✓
```

## Verification Test (PASSED Aug 1)
4-leg income journal, zero-sum verified. Cashflow view returns correct running balance.

## Key Queries
```sql
-- Current balances per account
SELECT a.name, a.type, COALESCE(SUM(t.amount), 0) as balance
FROM dealsdesk.accounts a
LEFT JOIN dealsdesk.transactions t ON t.account_id = a.id
GROUP BY a.id, a.name, a.type ORDER BY a.type, a.name;

-- Revenue by stream this month
SELECT stream_name, revenue, cogs, fees, net_profit 
FROM dealsdesk.stream_revenue WHERE period = '2026-08-01';

-- Budget vs actual
SELECT b.name, b.amount as budget, 
  COALESCE(SUM(CASE WHEN t.amount > 0 THEN t.amount ELSE 0 END), 0) as spent
FROM dealsdesk.budgets b
LEFT JOIN dealsdesk.transactions t ON ... -- link via category
GROUP BY b.id, b.name, b.amount;
```
