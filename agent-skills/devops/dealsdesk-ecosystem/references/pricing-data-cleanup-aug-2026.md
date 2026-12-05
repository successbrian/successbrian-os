# Pricing Data Trustworthiness (Aug 1, 2026)

## The Problem

DealsDesk left test data in multiple pricing tables across `ecosystem_central`. On Aug 1, 2026, 345 rows across 11 tables were purged after Brian discovered stale/unverified pricing being presented as real.

## Tables Purged

| Table | Rows Deleted | Issue |
|-------|:----------:|-------|
| `price_reference` | 186 | No source URLs, fake prices |
| `sourcing_price_history` | 91 | Pre-Aug dates, no verification |
| `price_tracking` | 88 | Pre-Aug dates, no sources |
| `price_alerts` | 42 | No source/date columns at all |
| `price_snapshot_log` | 37 | No source/date columns |
| `price_history` | 36 | Pre-Aug dates |
| `alibaba_price_history` | 20 | No source/date columns |
| `procurement_price_alerts` | 16 | No source/date columns |
| `platform_price_history` | 7 | Pre-Aug dates |
| `component_market_pricing` | 5 | No source/date columns |
| `storage_sourcing_tiers` | 5 | $18 NVMe from 2022-2023 era |
| `pricing_intelligence` | 3 | No source_url |
| `market_pricing` | 0 | Empty already |

## Before Presenting Any Price

Check three things:
1. **source_url** exists and is not null
2. **checked_at / last_updated / fetched_at** is within 7 days
3. **Price is plausible** — not obviously wrong (e.g., $18 NVMe in 2026)

If any fail: tell Brian the database doesn't have verified pricing and ask what to budget.

## Cleanup Query

```sql
-- Find tables without source columns
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public' AND table_name LIKE '%price%'
AND table_name NOT IN (
  SELECT DISTINCT table_name FROM information_schema.columns 
  WHERE table_schema = 'public' 
  AND column_name IN ('source','source_url','last_checked','checked_at','fetched_at','last_updated')
);

-- Nuke stale data in tables WITH date columns
DELETE FROM <table> WHERE <date_col> < NOW() - INTERVAL '7 days' OR <date_col> IS NULL;
```

## Build Budget Model

- ONE monthly budget: `ecosystem_budget.monthly_limit` ($1,600 as of Aug 2026)
- `builds.estimated_cost` = what the build costs, NOT a per-build budget
- Priority 1 builds funded first from the shared pool
- `ecosystem_budget.spent_this_month` tracks actual spend
