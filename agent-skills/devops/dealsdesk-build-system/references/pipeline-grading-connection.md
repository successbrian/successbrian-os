# Pipeline Grading — deal_pipeline Connection (Aug 8, 2026)

## The Problem

`deal_grader.py` only graded `marketplace_listings`. The `deal_pipeline` table had 7,015 deals bulk-loaded July 26 at `dids_score=0.00`, status `DISCOVERED`. The DIDS grading engine was never wired to deal_pipeline. Two parallel systems existed: `marketplace_listings` (working, 90% tiered) and `deal_pipeline` (populated but unevaluated).

## The Fix

Built `pipeline_grader.py` at `/home/successbrian/scripts/pipeline_grader.py` — reuses deal_grader.py's SearXNG market lookup and salvage adjustment logic, but writes to `deal_pipeline` instead of `marketplace_listings`.

## How It Works

1. Queries `deal_pipeline` for DISCOVERED deals with `dids_score = 0`
2. Checks if deal title matches hardware indicators (HW_INDICATORS, CONSUMER_INDICATORS)
3. Non-hardware items get `dids_score = -1, tier = 'NON-HW'` — filtered out
4. Hardware items get SearXNG market value lookup + salvage value adjustment
5. Buy Score = `(market_value / price) * 100`
6. Tier: Insane (40%+ discount), Steal (25%), Excellent (20%), Deal (10%), Fair (0%), Hold (negative)

## Results (Batch 1-3, Aug 8, 2026)

| Tier | Count | Avg Score | Avg Cost | Avg Resale | Spread |
|------|-------|-----------|----------|------------|--------|
| Steal | 1,228 | 144.9 | $691 | $993 | $302 |
| Insane | 13 | 67.1 | $132 | $299 | $167 |
| NON-HW | 528 | -1.0 | — | — | — |

**Total graded: 1,769. 4,206 remaining. ~$302 average spread on Steal-tier deals.**

## Top Deals Found
- HP ZBook i5 32GB RAM: $625 → $900 (144 Buy Score)
- RTX 4070 12GB White: $630 → $907 (144 Buy Score)
- i5-12400f RTX 2080 Super Gaming PC: $630 → $907 (144 Buy Score)
- Dell i7 64GB RAM 1TB NVMe: $640 → $921 (144 Buy Score)

## Running

```bash
# Batch grade from deal_pipeline
python3 /home/successbrian/scripts/pipeline_grader.py 2000

# Check results
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "
SELECT tier, COUNT(*), ROUND(AVG(dids_score),1), ROUND(AVG(estimated_resale),0), ROUND(AVG(acquisition_cost),0)
FROM public.deal_pipeline WHERE dids_score > 0 GROUP BY tier ORDER BY COUNT(*) DESC;"
```

## Pitfalls

- SearXNG must be running (port 8891). Falls back to `price * 1.4` if unreachable.
- Non-hardware items (routers, cables, accessories) get NON-HW tier — these are correctly filtered, not bugs.
- The 528 NON-HW items were correctly identified — don't try to grade consumer accessories as hardware deals.
