# Revenue Verification Pattern (Aug 30, 2026)

## The Rule

**Summary tables can lie; source tables tell the truth.**

Before connecting revenue data to any goal, verify from the actual transaction table, not aggregated summary tables.

## The Incident

Aug 30: DealsDesk goal was wired to `money_flow` stream_groups `hw_disposition` ($2,710) + `ai_hw_sales` ($2,612) = $5,322. This was reported as "DealsDesk current revenue."

Reality: `public.flip_items` (actual DealsDesk flip transactions) is EMPTY. Zero items sold. The $5,322 came from unrelated hardware disposition and AI hardware build sales — not DealsDesk flips at all.

## How to Verify Revenue for Any Goal

1. **Identify the source table** — what table actually records transactions for this business model?
   - DealsDesk flips → `public.flip_items` (columns: id, lot_id, flip_status, acquisition_cost, profit, sold_at)
   - Affiliate commissions → `public.affiliate_optimization` (currently empty)
   - Marketplace sales → `public.marketplace_listings`
   - Money flow summary → `public.money_flow` (UNTRUSTED unless stream_group is verified)

2. **Run a live count query** — never trust a summary table without confirming:
   ```sql
   -- DealsDesk: check flip_items
   SELECT flip_status, COUNT(*) FROM public.flip_items GROUP BY flip_status;
   -- Must show 'sold' rows with profit > 0 for revenue to be real

   -- Affiliate: check affiliate_optimization
   SELECT COUNT(*) FROM public.affiliate_optimization WHERE revenue > 0;
   -- Must show rows for affiliate revenue to be real
   ```

3. **Only then wire to goal** — update `successbrian_os.sbos_goals.current_revenue` only after confirming source data exists.

## Source Table Map (verified Aug 30, 2026)

| Business | Source Table | Revenue Column | Status |
|----------|-------------|----------------|--------|
| DealsDesk flips | `public.flip_items` | profit (where flip_status='sold') | EMPTY — no sales |
| Affiliate commissions | `public.affiliate_optimization` | revenue | EMPTY |
| Marketplace sales | `public.marketplace_listings` | sale_price | needs verification |
| Oliabo/Got Backup | N/A — affiliate model | N/A | no tracking table yet |

## Key Lesson

Never trust `money_flow` stream_groups at face value. `hw_disposition` and `ai_hw_sales` existed in that table with real dollar amounts, but they weren't DealsDesk revenue. Always trace back to the actual transaction table.
