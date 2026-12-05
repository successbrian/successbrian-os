---
title: Infra Grader Diagnostics — Aug 30 Session Update
author: Altair
created: 2026-08-30
---

# Aug 30, 2026 Session Update — Infra Grader Diagnostics

Companion to `references/infra-grader-diagnostics.md`. Captures findings from the 6-hour local infra grader cron run that reported "Graded 0 items".

## 1. Grade Result: "Graded 0 items" (Exit Code 0)

Executive summary: **Healthy idle state — not a failure.** The grader ran successfully (exit code 0) but found 0 items to process. Root cause: all 557 `infra_sourcing` items in `marketplace_listings` have already been graded by the 24/7 DealsDesk agent.

## 2. Root Cause: Lost Race to 24/7 Agent

### Queue Status (verified live)

```
grading_queue: done(26363) | graded(516) | skipped(5576) | completed(1) | pending(2)
```

The 2 pending items are **orphans** — `grading_queue` entries (IDs 39890, 39891) with `listing_id`s (787939, 785953) that no longer exist in `marketplace_listings` (max_id=804196). The grader's JOIN (`grading_queue.listing_id = marketplace_listings.id`) naturally excludes these orphaned rows.

### 24/7 Agent Active

Recent grading activity (last 24h):
- 15 infra_sourcing items marked `graded` by the 24-hour grader
- 5 infra_sourcing items marked `skipped`
- Newest infra items created at 2026-08-29 18:39 (20 items that day)

All 557 infra_sourcing items already have `deal_tier` values (DROPPED: 258, GOOD_DEAL: 174, EXCELLENT_DEAL: 24, STEAL: 19, etc.) — fully processed by the 24/7 agent.

## 3. SearXNG Health — Two Instances, Different Endpoints

**Critical finding:** There are TWO SearXNG instances on K11 Alpha, and the diagnostics document references the wrong one for this grader.

### Docker SearXNG (used by grade_infra_local.py)

- Container: `searxng-alpha`
- Port: 8891 → 8080 (Docker internal)
- Config: `/opt/searxng/conf/settings.yml`
- **Bing engine**: ✅ Working (10 results for "test" query)
- **DuckDuckGo engine**: ❌ Broken — returns CAPTCHA, 0 bytes, `ConnectTimeout` to `html.duckduckgo.com`

### node SearXNG (used by agent search pipelines)

- Reverse proxy on port 8888 (external IP `100.118.196.66`)
- localhost returns health stub `"OK"` (not real SearXNG)
- External IP returns real SearXNG JSON
- `searxng-native.service` is **masked**

**The grader (`grade_infra_local.py` line 16) uses Docker SearXNG with `&engines=bing` explicitly**, so it is **unaffected** by the DuckDuckGo breakage. Any system querying `127.0.0.1:8891/search` WITHOUT `&engines=bing` will hang on DuckDuckGo.

### Verification Commands

```bash
# Grader's actual searxng_search function uses:
# url = f"http://127.0.0.1:8891/search?q={q}&format=json&engines=bing"

# Test the grader's endpoint:
curl -s "http://127.0.0.1:8891/search?q=test&format=json&engines=bing" | python3 -c "import sys,json; print(len(json.load(sys.stdin).get('results',[])))"
# → 10 (working)

# Test DuckDuckGo (expected to fail):
curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:8891/search?q=test&format=json&engines=duckduckgo"
# → 0 (timeout / empty)
```

## 4. Scheduling Gap

`grade_infra_local.py` is **not scheduled** in any crontab:
- Not in user crontab (`crontab -l`)
- Not in Hermes dealsdesk profile `cron/jobs.json`
- The `dealsdesk-4hr-grader` cron runs `enhanced_deal_grader.py`, NOT this script

It is **executed on-demand only** by this cron job invocation. To schedule at 6-hour intervals:

```cron
0 */6 * * * /usr/bin/python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py
```

## 5. Orphaned Queue Cleanup

```sql
-- Clean up orphaned pending entries:
DELETE FROM grading_queue 
WHERE status='pending' 
  AND listing_id NOT IN (SELECT id FROM marketplace_listings);
```

## 6. A2A Hub (Aug 30)

- Endpoint: `http://127.0.0.1:18087`
- Status: healthy, `{"agents": {}}` (0 registered)
- Server: `k11-alpha-a2a`, version 3.0.0, uptime ~29 hours
- `rpc.discover` method NOT available on this version — use `agents/list`
- Note: the AGENTS.md pre-flight mentions `http://100.118.196.66:18087` (external IP) as the A2A hub, but the grader's scripts use `127.0.0.1:18087` (localhost). Both resolve to the same service on K11 Alpha.
