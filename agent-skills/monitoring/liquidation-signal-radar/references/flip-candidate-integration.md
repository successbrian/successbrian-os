# Flip Candidate Integration: Liquidation Radar → DealsDesk

Session: 2026-09-16. Concrete wiring spec for connecting the radar's
`dealsdesk.liquidation_signals` output into a scored flip-candidate queue.

## Integration Points (from reading real code)

- Signal source: `/home/dealsdesk/scripts/liquidation_radar.py` —
  `collect_signals()` line 462, `insert_signals()` line 475. Writes to
  `dealsdesk.liquidation_signals`. No changes needed.
- Margin computation: `/home/dealsdesk/scripts/scoring_formulas.py` —
  `calc_net_margin()` line 365. Uses PLATFORM_FEE_RATE=0.13.
  Import: `from scoring_formulas import calc_net_margin`.
- Grade lookup: `/home/dealsdesk/grading_engine.py` —
  `find_market_value()` line 354 returns (mv, desc, low, high);
  `compute_tier()` line 462 returns tier string.
- Candidate write: NEEDS NEW FUNCTION `insert_flip_candidate()` in
  `/home/dealsdesk/dealsdesk_agent.py`. Pattern: `save_deal()` line 232.
- Existing candidate table: `arbitrage_opportunities` (dealsdesk_agent.py
  line 2929 INSERT template). Partial overlap but lacks signal provenance.
- API endpoint: NOT implemented. Add to `/home/dealsdesk/deal_api.py`.

## Schema Decision

Create `dealsdesk.flip_candidates` (new table, not extending
`arbitrage_opportunities`):
id, source_signal, item, grade, source_price, sold_price_estimate,
fees, shipping, net_margin, confidence, created_at, status.
Create via `sudo -u postgres psql`, then GRANT DML (successbrian has
DML only, no CREATE — dealsdesk schema owned by postgres).

## Margin Threshold Reality Check

20% threshold (dealsdesk.yaml:521) is high for enterprise cards at small
spreads. Tesla P40 example: source $239 + shipping $15 = $254 cost.
Sold $265 x 0.87 = $230.55 net. Margin = -9.2%. FAILS.
Recommend 10% secondary tier for panic_pricing_pivot signals.

## Live DB State (Sep 2026)

`dealsdesk.liquidation_signals` has 132 rows across 6 signal types:
- insider_selling_talent_flight: 109
- debt_servicing_wall: 10
- duplicative_capacity_glut: 4
- power_grid_ceiling: 4
- component_inventory_pileup: 2
- tier2_cloud_bankruptcy: 2
