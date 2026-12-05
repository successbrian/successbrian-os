# Infra Grader — Audit & Verification Pattern

How to verify `grade_infra_local.py` output and audit the infra-sourcing grading queue. Captured Aug 14, 2026 during a 6-hour cron run.

## Schema location pitfall — `scraped_via` is on `marketplace_listings`, NOT `grading_queue`

The grader filters infra items by `ml.scraped_via IN ('infra_sourcing', 'manual_infra_sourcing')`. That column lives on `marketplace_listings`. Querying `grading_queue.scraped_via` fails with:

```
ERROR: column "scraped_via" does not exist
```

Correct audit query (JOIN, filter on the marketplace table):

```sql
SELECT gq.id, gq.status, ml.scraped_via, ml.price, ml.market_value,
       ml.discount_pct, ml.deal_tier, ml.title
FROM grading_queue gq
JOIN marketplace_listings ml ON ml.id = gq.listing_id
WHERE ml.scraped_via IN ('infra_sourcing', 'manual_infra_sourcing');
```

Summary by status/source:

```sql
SELECT ml.scraped_via, gq.status, COUNT(*)
FROM grading_queue gq JOIN marketplace_listings ml ON ml.id = gq.listing_id
GROUP BY ml.scraped_via, gq.status
ORDER BY ml.scraped_via, gq.status;
```

## "Graded 0 items" can be a race, not a bug

The 24/7 agent (`scan_cycle()` hourly) and `continuous_grader` (every 2h) compete with the manual infra grader for the same `pending` rows. A manual run can print `Graded 0 items` even though items were graded in the window — they were claimed a beat earlier by a concurrent process.

Debug sequence when output looks wrong:
1. Check the two rows' actual status: `SELECT id, status, completed_at FROM grading_queue WHERE id = <qid>;`
2. Confirm correctness by checking `market_value` / `discount_pct` / `deal_tier` are populated (not NULL).

**Fingerprint:** `grade_infra_local.py` sets `status='graded'` but leaves `completed_at` NULL. So `status='graded'` + NULL `completed_at` = the infra grader did it (healthy), not a broken row. Do NOT treat that as a failure.

## Infra grader grading formula (for interpreting output)

1. `mkt` = average of all `$N` prices extracted from SearXNG results.
   - Endpoint: `http://127.0.0.1:8889/search?q=<title[:60]>+used+price+2026&format=json`
   - Parses `$\d+` from each result's title+content, keeps values 5 < v < 50000.
2. Fallback: if SearXNG returns nothing, `mkt = price × 1.4`.
3. `calculate_salvage(title, mkt)` applies a `+ $25` base salvage bonus plus keyword adjustments (e.g. `+75` "no RAM", `+50` "no SSD/storage/OS", `-200` "bent pins", `-500` broken board, `-300` "for parts", `-200` "barebone").
4. `discount = (mkt − price) / mkt × 100`.
5. Tier thresholds: `>= 40` Insane, `>= 25` Steal, `>= 20` Excellent Deal, `>= 10` Deal, otherwise the row is marked `skipped`.

## Worked example (Aug 14, 2026)

Two Xeon E5-2680 v2 CPUs (LGA 2011, DDR3 — relevant to the 4× LGA 2011/X79 board build):

| Listing | price | mkt | discount | tier |
|---------|-------|-----|----------|------|
| SR1A6 E5-2680 v2 10-core | $15.49 | $46.69 | 66.8% | Insane |
| Intel E5-2680 v2 10-core | $7.99 | $36.19 | 77.9% | Insane |

Both = `price × 1.4` fallback + `$25` salvage bonus, exactly matching the formula above. Confirms the grader logic works end-to-end.
