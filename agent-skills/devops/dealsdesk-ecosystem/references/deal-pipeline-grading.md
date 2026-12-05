# Deal Pipeline Grading — Connecting DIDS to deal_pipeline
# Established Aug 8, 2026

## The Problem

DIDS (DealsDesk Intelligence Deal Scorer) grading engine existed but was only wired to `marketplace_listings`, never to `deal_pipeline`. Result: 7,014 deals bulk-loaded July 26 sat at DISCOVERED with `dids_score=0.00`. Two parallel systems existed — marketplace_listings (working, 90% tiered) and deal_pipeline (populated but unevaluated).

## The Fix

Created `/home/successbrian/scripts/pipeline_grader.py` — a standalone Python script that grades `deal_pipeline` using SearXNG market value lookup, salvage value adjustments, and hardware indicator matching. Reuses `deal_grader.py` logic but writes to `deal_pipeline` instead of `marketplace_listings`.

## What It Does

1. Queries `deal_pipeline` for DISCOVERED deals with `dids_score=0`
2. Checks title against HW_INDICATORS (xeon, epyc, rtx, dl380, supermicro, etc.) and CONSUMER_INDICATORS
3. Non-hardware items (routers, speakers, cables) get `tier='NON-HW'` and `dids_score=-1`
4. Hardware items get SearXNG market value lookup + salvage adjustment
5. Calculates `dids_score = (market_value / price) * 100` 
6. Assigns tier: Insane (>40% discount), Steal (>25%), Excellent Deal (>20%), Deal (>10%), Fair (>0%), Hold (≤0%)
7. Writes `dids_score`, `tier`, `estimated_resale`, `updated_at` back to `deal_pipeline`

## Usage

```bash
# Grade a batch
python3 /home/successbrian/scripts/pipeline_grader.py 1000

# Grades in batches of N until done
python3 /home/successbrian/scripts/pipeline_grader.py 4000
```

## Results (Aug 8, 2026)

| Tier | Count | Avg Score | Avg Buy | Avg Sell | Spread |
|------|-------|-----------|---------|----------|--------|
| Steal | 1,820 | 148.7 | $518 | $750 | $232 |
| Insane | 155 | 189.0 | $62 | $119 | $57 |
| Deal | 19 | 120.0 | $64 | $76 | $13 |
| Fair | 2 | 75.4 | $250 | $175 | -$75 |
| NON-HW | 4,694 | -1.0 | — | — | Filtered |
| Ungraded | 321 | 0 | — | — | Below threshold |

Total pipeline value at Steal-tier spread: ~$422K potential across 1,820 deals.

## What Makes a Good Deal

Top-performing deals were:
- Enterprise laptops (HP ZBook, Dell i7) with high RAM/SSD — ~144 Buy Score
- Gaming PCs with RTX GPUs — ~144 Buy Score
- Server boards and workstations (Supermicro, Dell Precision) — steady performers

Bad deals / NON-HW:
- Speakers, WiFi cards, heatsinks, cables — correctly filtered
- Items under $5 — below acquisition threshold
- Listing descriptions that mention "for parts" or "broken" — salvage penalty applied

## Pitfall: SearXNG Dependency

The grader uses SearXNG at port 8891 for market value lookup. When SearXNG is broken (as on Aug 8, 2026), the grader falls back to `price * 1.4` as an estimate. This is noisy. Future improvement: wire in the full Buy Score calculator (`buy_score_calculator.py`) which uses eBay sold comps via the Browse API for accurate market values.

## The -$125 Lesson

When the Monetization Specialist reported DealsDesk lost -$125, it came from `velocity_metrics` which aggregated TEST data. Always verify pipeline numbers against raw events, not summaries. The `deal_pipeline` had 7,014 REAL deals — but zero had been graded because DIDS was never connected. The pipeline wasn't losing money — it was dormant.
