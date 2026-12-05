# Infra Grader Runtime Pitfalls

Collected from Sep 19 2026 grader run and prior diagnostics.

---

## "Graded 0 items" — Diagnostic Sequence

When `grade_infra_local.py` outputs "Graded 0 items", check in order:

1. **Queue empty?** `SELECT COUNT(*) FROM grading_queue WHERE status='pending';` — if 0, queue is caught up. Healthy if items already exist with grade_tier populated in marketplace_listings.

2. **Unsourced items?** `SELECT COUNT(*) FROM marketplace_listings WHERE scraped_via='infra_sourcing' AND market_value IS NULL;` — items exist but haven't been graded yet.

3. **Missing from queue?** `SELECT id FROM marketplace_listings WHERE scraped_via='infra_sourcing' AND id NOT IN (SELECT listing_id FROM grading_queue);` — items exist in DB but not in queue. Manually insert: `INSERT INTO grading_queue (listing_id, priority, status) VALUES (id, 3, 'pending') ON CONFLICT (listing_id) DO NOTHING;`

4. **SearXNG down?** Test: `curl -s "http://127.0.0.1:8891/search?q=xeon&format=json&engines=bing"` — if no valid JSON, SearXNG is down. Fallback is `price * 1.4` which often produces insufficient discount → items get skipped.

---

## SearXNG /health Endpoint Pitfall

`http://127.0.0.1:8891/health` returns a 404 HTML page (SearXNG default no-js page), NOT a health signal. The `/search` endpoint is the real test.

**Why this matters:** The grader script (`grade_infra_local.py`) relies on SearXNG Bing results for market price comparison. If `/search` is broken (timeout, wrong engine config, Bing API down), every item falls back to `price * 1.4` and most get skipped (insufficient discount).

**Verification:** Always test `/search` directly with a known hardware query.
