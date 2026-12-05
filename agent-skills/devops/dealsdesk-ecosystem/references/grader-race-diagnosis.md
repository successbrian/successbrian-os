# Grader Race Condition — Diagnosis Walkthrough

Sep 18 2026 — when running `grade_infra_local.py` on a 6h cron alongside the 24/7 DealsDesk agent, both compete for the same pending items in `grading_queue` without locking.

## Symptoms
- Local grader reports "Graded 0 items" despite pending items existing
- `grading_queue` items transition from `pending` → `done` (not `graded`) between check and report
- `marketplace_listings` shows correct `market_value`, `discount_pct`, `deal_tier` (graded by someone)

## Diagnosis SQL
```sql
-- 1. What's pending?
SELECT gq.id, gq.listing_id, ml.title, ml.price, gq.status, ml.scraped_via
FROM grading_queue gq
JOIN marketplace_listings ml ON gq.listing_id = ml.id
WHERE gq.status = 'pending' AND ml.scraped_via IN ('infra_sourcing', 'manual_infra_sourcing');

-- 2. Ground truth — are they graded in marketplace_listings?
SELECT id, market_value, discount_pct, deal_tier
FROM marketplace_listings
WHERE id IN (SELECT listing_id FROM grading_queue WHERE status='pending');

-- 3. Who graded what? Check status labels
SELECT status, COUNT(*) FROM grading_queue GROUP BY status;
-- "graded" = local grader, "done" = 24/7 agent, "skipped" = filtered out

-- 4. Is SearXNG healthy?
-- GET http://127.0.0.1:8891/search?q=test&format=json&engines=bing
-- Should return JSON with results array

-- 5. Is the 24/7 agent running?
ps aux | grep infra_sourcing | grep -v grep
ps aux | grep grade_infra | grep -v grep
```

## Case Study: Sep 18 2026
- 2 pending items: X9DRi-F ($137.98) and X9DR3-F ($138.98) — both X79 DDR3 ECC motherboards
- SearXNG healthy, infra_sourcing_engine running (PID 26584)
- Local grader found 0 pending → reported "Graded 0 items"
- Actual result: both graded as STEAL tier (~37% discount) by concurrent 24/7 agent
- Resolution: No action needed; items correctly graded

## Mitigation
- If "Graded 0 items" + pending items → assume race, no action needed
- Stagger grader schedules or use SELECT ... FOR UPDATE
- Trust marketplace_listings for ground truth, not grading_queue
