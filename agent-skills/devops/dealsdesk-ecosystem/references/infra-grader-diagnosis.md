# Infra Grader — 0-Items Diagnosis Reference

Updated: 2026-09-17

When `grade_infra_local.py` returns "Graded 0 items", check these causes in order.

## Cause 1: Queue Actually Empty (Common)
Check pending items matching the join criteria:
```sql
SELECT COUNT(*) FROM public.grading_queue gq
JOIN public.marketplace_listings ml ON gq.listing_id = ml.id
WHERE gq.status='pending'
  AND ml.scraped_via IN ('infra_sourcing', 'manual_infra_sourcing');
```
If 0 → nothing to grade. Normal between sourcing cycles.

## Cause 2: hw_indicators Too Narrow (Sep 17, 2026 — NEW)
**Intel Xeon CPU listings use "Intel" not "Xeon" in titles** (e.g., "Intel E5-2697v2 2696v2... 2011 CPU"). The `hw_indicators` list in `grade_infra_local.py` contains `'xeon'` but not `'intel'` + CPU model patterns. These listings pass the price check but fail the hardware indicator filter → silently skipped.

**Fix**: Add `'intel'`, `'e5-'`, `'e7-'` to `hw_indicators` in `grade_infra_local.py`.

Verification:
```sql
SELECT title, price FROM public.marketplace_listings
WHERE scraped_via='infra_sourcing'
  AND (deal_tier IS NULL OR deal_tier NOT IN ('Insane','Steal','Good'))
  AND title ILIKE '%intel%'
  AND (title ILIKE '%e5%' OR title ILIKE '%e7%' OR title ILIKE '%xeon%');
```

## Cause 3: Items Fairly Priced (Valid Skip)
SearXNG returns market comps >= asking price → discount < 40% threshold. The item is correctly skipped but the grader still reports 0. Check:
```sql
SELECT gq.id, ml.title, ml.price FROM public.grading_queue gq
JOIN public.marketplace_listings ml ON gq.listing_id = ml.id
WHERE gq.status='pending';
```

## Cause 4: SearXNG Unhealthy
If SearXNG at 127.0.0.1:8891 is down, all `searxng_search()` calls return None → mkt defaults to price x 1.4 -> discount ~28.6% -> Steal tier -> should still grade. If ALSO failing: check `curl http://127.0.0.1:8891/health`.

## Cause 5: Lost Race to 24/7 Agent
The 24/7 agent (`dealsdesk_agent.py`) may have graded items before the local grader ran. Check process: `ps aux | grep dealsdesk_agent`. If running, 0-graded likely means the agent already handled it.