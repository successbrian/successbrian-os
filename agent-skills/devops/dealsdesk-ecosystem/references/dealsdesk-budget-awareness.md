# DealsDesk Budget Awareness — Implementation Reference

## Overview

Wired Jul 25, 2026. DealsDesk now queries budget envelopes from the database and adjusts deal tiers and Buy Scores based on working capital utilization.

## Budget Envelopes Table

```sql
-- Query active budget envelopes
SELECT * FROM budget_envelopes WHERE active = true;
```

Current values (in DB):
| Envelope | Amount |
|----------|--------|
| working_capital | $600 |
| growth_upgrades | $300 |
| liquidity_reserve | $100 |
| **Total** | **$1,000/mo** |

## `get_budget_envelopes()` — dealsdesk_agent.py

Queries `budget_envelopes` table for active envelopes. Returns dict with working_capital, growth_upgrades, liquidity_reserve values.

## `budget_aware_tier()` — dealsdesk_agent.py

Downgrades deal tier when acquisition price exceeds working capital:
- `price > working_capital` → tier downgraded one level
- Insane → Steal, Steal → Good, Good → Fair
- No penalty when price ≤ working_capital

**Bug fixed Jul 25:** Removed erroneous `and working_capital < 600` condition that prevented penalty from triggering.

## Buy Score Budget Modifier — buy_score_calculator.py

Added `working_capital=600` param to `calculate_buy_score()`. Budget modifier applied after base score:
- `price > 50% of working_capital` → multiply score by 0.85
- `price > 80% of working_capital` → multiply score by 0.70

### Buy Score Live Liquidity Demand (Jul 25, 2026)

The `liquidity` multiplier in Buy Score is now computed live from eBay secondary market data instead of being hardcoded at 1.0.

**How it works:**
1. `get_sold_comps()` fetches sold items matching the query (returns `itemSummaries` + `totalMatched`)
2. `get_active_listings_count()` fetches count of active (unsold) listings for the same query
3. `calc_liquidity_demand(sold_count, active_count)` computes demand rating: `clamp(1.0, 5.0, (sold/active) × 2.5)`
4. The demand rating replaces the hardcoded `liquidity = 1.0` in the Buy Score formula
5. Falls back to `liquidity = 1.0` when sold_count < 5 (minimum sample size) or active_count is unavailable

**Integration in `save_deal()`:** When saving a new listing, DealsDesk now fetches live eBay sold comps and active listing counts, computes the Buy Score with live liquidity, and stores the numeric score in the `deal_score` column. Falls back to priority label (e.g., "p1") if eBay API fails.

See `references/dealsdesk-live-liquidity.md` for full implementation details.

## Daily Sweep Report — daily_sweep_report.py

Added Step 4: query budget envelopes. Budget summary included in Telegram alert body.

## Verification

```bash
# Test budget_aware_tier()
python3 -c "
from dealsdesk_agent import budget_aware_tier
print(budget_aware_tier(700, 'Insane', 600))  # → Steal
print(budget_aware_tier(50, 'Good', 600))     # → Good
"

# Test Buy Score with budget modifier
python3 -c "
from buy_score_calculator import calculate_buy_score
print(calculate_buy_score(700, 0.5, 1.0, 1.0, working_capital=600))
# → score with 0.85x modifier (price > 50% WC)
"

# Verify budget envelopes in DB
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "SELECT * FROM budget_envelopes WHERE active = true;"
```

## Key Files

| File | Change |
|------|--------|
| `/home/dealsdesk/dealsdesk_agent.py` | Added `get_budget_envelopes()`, `budget_aware_tier()`, updated `save_deal()` with live Buy Score |
| `/home/successbrian/.hermes/profiles/dealsdesk/scripts/buy_score_calculator.py` | Added `working_capital` param, budget modifier logic, live liquidity demand |
| `/home/dealsdesk/daily_sweep_report.py` | Added budget envelope query, budget_section in Telegram body |