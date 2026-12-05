# DealsDesk Live Liquidity Demand — Implementation Reference

## Overview

Wired Jul 25, 2026. The Buy Score calculator now computes liquidity demand live from eBay secondary market data instead of using a hardcoded `liquidity = 1.0` multiplier.

## What Changed

### `buy_score_calculator.py`

**Added:**
- `_ebay_search()` — generic eBay Browse API helper returning `(itemSummaries, totalMatched)` from pagination
- `get_active_listings_count(token, query, limit=20)` — queries eBay for active (unsold) listings, returns total count
- `get_sold_comps()` now returns `(itemSummaries, totalMatched)` tuple instead of just `itemSummaries`
- `sys.path` insertion to import `calc_liquidity_demand` from `/home/dealsdesk/scripts/scoring_formulas.py`
- `active_count` parameter to `calculate_buy_score()` — when provided with >=5 sold items, computes live liquidity demand

**Modified:**
- `calculate_buy_score()` — liquidity multiplier now computed via `calc_liquidity_demand(sold_count, active_count)` instead of hardcoded `1.0`
- Details string now includes liquidity score and why fallback was used
- `__main__` block updated to demonstrate live liquidity scoring

### `dealsdesk_agent.py`

**Added:**
- Import of `calculate_buy_score`, `get_active_listings_count`, `get_sold_comps` from `buy_score_calculator`
- In `save_deal()`: fetches eBay token, gets sold comps + active count, computes Buy Score with live liquidity
- Stores numeric buy score in `deal_score` column (falls back to priority label "p1"/"p2"/"p3" if eBay API fails)

## Liquidity Demand Formula

```python
# From scoring_formulas.py
def calc_liquidity_demand(sold_count_30d, active_count_30d):
    if active_count_30d <= 0 or sold_count_30d < 5:
        return 1.0  # Insufficient data
    sell_through = sold_count_30d / active_count_30d
    demand = sell_through * 2.5
    return max(1.0, min(5.0, demand))
```

**Interpretation:**
- demand = 1.0 → neutral (insufficient data or very slow sell-through)
- demand = 2.0 → moderate demand (e.g., 20 sold / 25 active)
- demand = 5.0 → very high demand (e.g., 50 sold / 10 active)

## Integration in save_deal()

```python
# Live Buy Score with liquidity demand from eBay secondary market data
buy_score = None
try:
    token = get_ebay_token()
    if token:
        query = f"{title} {condition}"
        sold_items, _ = get_sold_comps(token, query, limit=15)
        active_count = get_active_listings_count(token, query, limit=15)
        if sold_items:
            buy_score, _ = calculate_buy_score(
                price, sold_items, condition,
                working_capital=600, active_count=active_count,
            )
except Exception as e:
    LOG.warning("Buy Score computation failed for %s: %s", title[:60], e)

deal_score = round(buy_score, 4) if buy_score is not None else f"p{priority}"
```

## Verification

```bash
# Test liquidity demand computation
python3 -c "
import sys
sys.path.insert(0, '/home/dealsdesk/scripts')
sys.path.insert(0, '/home/successbrian/.hermes/profiles/dealsdesk/scripts')
from buy_score_calculator import calculate_buy_score, calc_liquidity_demand

# High demand: 40 sold / 50 active
print('High demand:', calc_liquidity_demand(40, 50))  # → 2.0

# Low demand: 5 sold / 100 active
print('Low demand:', calc_liquidity_demand(5, 100))  # → 1.0 (clamped)

# Insufficient data: 2 sold / 40 active
print('Insufficient:', calc_liquidity_demand(2, 40))  # → 1.0
"

# Test full Buy Score with live liquidity
python3 -c "
import sys
sys.path.insert(0, '/home/dealsdesk/scripts')
sys.path.insert(0, '/home/successbrian/.hermes/profiles/dealsdesk/scripts')
from buy_score_calculator import calculate_buy_score

sold = [{'price': {'value': str(300 + i*10)}} for i in range(40)]
score, details = calculate_buy_score(400, sold, 'Used', working_capital=600, active_count=50)
print(f'Score: {score:.4f} - {details}')
"

# Verify dealsdesk_agent.py syntax
python3 -m py_compile /home/dealsdesk/dealsdesk_agent.py && echo "OK"

# Verify buy_score_calculator.py syntax
python3 -m py_compile /home/successbrian/.hermes/profiles/dealsdesk/scripts/buy_score_calculator.py && echo "OK"
```

## Key Files

| File | Change |
|------|--------|
| `/home/successbrian/.hermes/profiles/dealsdesk/scripts/buy_score_calculator.py` | Added live liquidity demand, `get_active_listings_count()`, `_ebay_search()` helper |
| `/home/dealsdesk/dealsdesk_agent.py` | Imported buy_score_calculator functions, wired live liquidity into `save_deal()` |
| `/home/dealsdesk/scripts/scoring_formulas.py` | `calc_liquidity_demand()` — existing, now imported by buy_score_calculator |