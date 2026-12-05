# Deal Pipeline Stall — Aug 31 2026

## Symptom
```
Deal Pipeline (public.deal_pipeline):
  GRADED:  2,502 deals
  SCRAPPED: 5,042 deals
  LISTED:        0  ← DEAD END — deals never leave GRADED
  SOLD:          0
```

2,435 high-quality graded deals (Steal: 2,063 / Insane: 369 / SNATCH: 3) sit idle forever.

## Root Cause
The grading→listing gate never fires OR listing requires manual action that never happens.

Flip budget has $280 available capital — insufficient to absorb the pipeline but capital IS available.

## Query to Diagnose
```sql
-- Check deal_pipeline state distribution
SELECT status, tier, count(*) as cnt
FROM public.deal_pipeline 
GROUP BY status, tier
ORDER BY cnt DESC;

-- Check available budget
SELECT * FROM public.flip_budget;

-- Check if any deals have moved to LISTED ever
SELECT count(*) FROM public.deal_pipeline WHERE status = 'LISTED';

-- Check flip_sales for actual sold items
SELECT count(*), sum(revenue), sum(profit) FROM public.flip_sales WHERE sold_at >= CURRENT_DATE;
```

## Schema Reference
- `public.deal_pipeline` — deal_id, status (DISCOVERED/GRADED/RESERVED/ACQUIRED/IN_REPAIR/LISTED/SOLD/SETTLED/SCRAPPED), tier, dids_score, acquisition_cost, estimated_resale, fl_cogs
- `public.flip_budget` — starting_capital, available_budget, total_profit (updated Aug 26 — 5 days stale)
- `public.flip_sales` — inventory_id, listing_id, sale_price, revenue, cost_of_goods, profit, sold_at (no created_at — use sold_at)
- `public.flipped_items` — item_name, purchase_price, sale_price, profit, sale_date (no revenue column)

## Normal Revenue State
- `flip_pipeline_state.last_updated` should be recent (within hours)
- `flip_budget.available_budget` should grow with each sale
- `deal_pipeline` should have items in LISTED state, not just GRADED
