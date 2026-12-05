# Grader Idle Diagnostic — Aug 30 2026

## Incident Summary
**`grade_infra_local.py` ran and output `Graded 0 items`** — script exited cleanly (exit 0), DB connection OK, SearXNG reachable, but no pending items in grading_queue.

## Two Causes of "Graded 0 items" — Different Responses Required

### Cause A: Queue caught up by 24/7 agent (NORMAL — do nothing)
The 24/7 `dealsdesk_agent.py` (systemd `dealsdesk-agent.service`) continuously scans and grades items in real-time. By the time the 6-hour local grader cron runs, the 24/7 agent has already processed every item:

```sql
-- Check: zero pending = queue caught up
SELECT COUNT(*) FROM grading_queue gq
JOIN marketplace_listings ml ON gq.listing_id = ml.id
WHERE gq.status = 'pending'
  AND ml.scraped_via IN ('infra_sourcing', 'manual_infra_sourcing');
-- → 0
```

**Response:** This is the expected state. The local grader is a safety net, not the primary processor. Do NOT restart any services. Wait for the next sourcing cycle.

### Cause B: Sourcing engine rate-limited on eBay API (UPSTREAM BLOCK — do not touch grader)
The `infra_sourcing_engine.py` (runs from `~/.hermes/profiles/dealsdeck/scripts/`) sources new items via eBay Browse API. When eBay returns HTTP 429, the sourcing engine retries with backoff (12s, 20s, 28s, 36s) then skips the search term. No items → empty queue → grader finds nothing.

```bash
# Check: infra_sourcing_engine rate-limited
tail -5 /tmp/infra_sourcing_output.txt
# → RATE LIMITED (429) on '...' — backing off 12s (attempt 1/5)
```

**Response:** DO NOT restart the grader or gateway. The bottleneck is eBay API rate limiting, shared by both the 24/7 agent and the sourcing engine. Wait for rate limit window to reset (typically 5-15 minutes). Verify eBay API credentials haven't expired.

## Critical Distinction: Grader uses SearXNG, NOT eBay API

The local grader (`grade_infra_local.py`) does NOT use eBay API directly. It uses **SearXNG** running as a Docker container on **port 8891** (not the Node SearXNG on 8888):

```python
# grader's search function — uses SearXNG, not eBay
url = f"http://127.0.0.1:8891/search?q={q}&format=json&engines=bing"
```

This means:
- ✅ Grader is NOT affected by eBay API 429 rate limits
- ✅ Grader's SearXNG dependency is verifiable via `curl http://127.0.0.1:8891/search?q=test&format=json&engines=bing`
- ❌ If grader outputs "Graded 0 items" and SearXNG is unreachable, THAT is a real problem
- ❌ If grader outputs "Graded 0 items" and SearXNG is healthy, it means no pending items exist (Causes A or B above)

## Diagnostic Flow

```bash
# Step 1: Run the grader — it reports "Graded 0 items"
python3 ~/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py

# Step 2: Check SearXNG health (grader's dependency)
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8891/search?q=test&format=json&engines=bing
# 200 = healthy (grader CAN search, just nothing to search for)

# Step 3: Check pending count in grading_queue
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "
  SELECT COUNT(*) FROM grading_queue WHERE status = 'pending'
  AND listing_id IN (SELECT id FROM marketplace_listings WHERE scraped_via IN ('infra_sourcing','manual_infra_sourcing'));
"
# 0 = queue empty

# Step 4: If queue empty, check which cause
# Check 24/7 agent activity (Cause A)
ps aux | grep dealsdesk_agent | grep -v grep
journalctl -u dealsdesk-agent.service --since "2h ago" --no-pager | tail -5
# Look for "New: 0 | Total hits: 0" + "Rate limited" = Cause B

# Check infra_sourcing_engine (Cause B)
ps aux | grep infra_sourcing | grep -v grep
tail -10 /tmp/infra_sourcing_output.txt | grep -i "rate limited\|429"
```

## Related Pitfalls
- `grade_infra_local.py` runs from `~/.hermes/profiles/dealsdesk/scripts/` NOT `/home/dealsdesk/scripts/`
- SearXNG Docker port is 8891; Node SearXNG is 8888 — the grader hardcodes 8891
- Both 24/7 agent and infra_sourcing_engine share eBay API rate limits
