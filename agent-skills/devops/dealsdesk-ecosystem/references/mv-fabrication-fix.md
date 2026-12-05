# grade_deals.py market_value fabrication fix (2026-09-17)

## The bug

`/home/dealsdesk/scripts/grade_deals.py` computed:
```python
cat_multipliers = {'electronics': 1.5, 'computer-parts': 1.1, 'computers': 1.15}
multiplier = cat_multipliers.get(subcategory, 1.3)
market_value = round(price * multiplier, 2)
```
This FABRICATED a fake "discount" on every listing — a 1.5x multiplier on the ask price = a fake
33% "discount" before any real comp was consulted, manufacturing phantom STEAL/SNATCH tiers. It is
one of several MV-inflation paths (also: jawa.gg `MV = price * 125`, the `$555` default-MV stamped
on failed lookup, and the `market_value = max_price * 2` scoring formula).

## The fix (applied)

Replaced with a real-comp lookup, `lookup_market_value(title)`:
1. Query `sourcing_price_history` (`sku`, `avg_price`, ordered by `confidence_score DESC`) — match
   sku words (len >= 3) against the title.
2. Fall back to `price_tracking` (`component`, `COALESCE(best_price, current_price)`).
3. Return `None` when no comp matches.

`grade_deal` now returns `(None, None, None, "needs_comp")` on no-comp, and the UPDATE stamps
`status='needs_comp'` + `deal_flags.no_comp=true` — NEVER a fabricated MV. Honest "we don't know"
beats fabricated "this is a steal."

## Caveat / top follow-up

The comp tables are weak for title-matching: `sourcing_price_history.sku` holds deal-specific IDs
(`X99_DEAL_809469`) not product names, `price_tracking` has only 46 clean components, and
`component_market_pricing` is empty (0 rows). So post-fix grading is honest-but-conservative (many
`needs_comp`). Top follow-up: populate a clean product→price comp table so the lookup actually matches.

## Verification

8/8 ad-hoc checks passed: fabrication string gone, `lookup_market_value` returns `None` for garbage
titles, `grade_deal` returns `None` MV + `needs_comp` on no-comp, watch script silent when healthy.
