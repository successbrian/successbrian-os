# grade_infra_local.py — 6h Cron Pattern & Pitfalls

Session-derived operational notes for the `grade_infra_local.py` 6-hour cron (deployed 2026-08-26, verified working with caveats).

## The Cron Itself

- **Script path:** `/home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py`
- **Trigger:** Altair 6h cron (NOT a registered Hermes cron job — invoked directly by the altair agent on a 6h schedule)
- **Target queue:** `grading_queue` rows with `marketplace_listings.scraped_via IN ('infra_sourcing','manual_infra_sourcing')`
- **Output:** Updates `marketplace_listings` (market_value, discount_pct, deal_tier) and marks `grading_queue` rows graded/skipped
- **Exit code 0 + "Graded 0 items"** is ambiguous: see pitfall below.

## ⚠️ PITFALL — Silent SearXNG Degradation

The script's `searxng_search()` returns `None` on any error and falls back to `mkt = price * 1.4`, which yields 0% discount → every item gets marked `skipped` → exit 0 with `Graded 0 items`. **This is indistinguishable from a healthy idle run.** When SearXNG is down, no error surfaces.

### Three-state disambiguation (run before declaring healthy)

```bash
# 1. SearXNG health
curl -s --max-time 5 -o /dev/null -w "HTTP %{http_code}\n" \
  "http://127.0.0.1:8889/search?q=test&format=json"
systemctl is-active searxng

# 2. Queue depth
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "
  SELECT gq.status, COUNT(*)
  FROM grading_queue gq JOIN marketplace_listings ml ON gq.listing_id = ml.id
  WHERE ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing')
  GROUP BY gq.status;"

# 3. Intake freshness
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "
  SELECT scraped_via, MAX(created_at), COUNT(*)
  FROM marketplace_listings
  WHERE created_at > NOW() - INTERVAL '7 days'
  GROUP BY scraped_via;"
```

| SearXNG | Queue | Intake | Diagnosis | Action |
|---------|-------|--------|-----------|--------|
| UP | empty | recent | Healthy idle | Log `idle`, no further work |
| DOWN | empty | recent | Fake-healthy | Restart searxng, log `failure`, alert |
| UP | stuck full | any | Intake dead | Check `infra_sourcing_engine.py` |
| DOWN | stuck full | stale | Cascaded | Restart searxng first, then re-evaluate |

### Cascade impact when SearXNG is down

- `grade_infra_local.py` — silently skips everything (false idle)
- `infra_sourcing_engine.py` — cannot fetch market prices for new intake, blocks new listings
- `enrichment/people-discovery` — SearXNG is primary search backend for the enrichment swarm
- Any agent that uses SearXNG for ad-hoc lookups — fails silently

**Single fix point:** `sudo systemctl start searxng` (or restart container if docker-managed). All four cascades recover when SearXNG comes back.

## system_operations_log Schema — Required for Cron Logging

The grader and all monitoring scripts log to `ecosystem_central.system_operations_log`. Schema (verified live 2026-08-26):

```sql
id                bigint PK
timestamp         timestamptz DEFAULT now()
subsystem         varchar(100) NOT NULL
action_type       varchar(100) NOT NULL
status            varchar(50)  NOT NULL
payload           jsonb        DEFAULT '{}'
llm_response      text
error_message     text
execution_time_ms integer
```

### Common mistake
The columns `operation`, `source`, `details`, `created_at` do NOT exist. Always verify live with `\d system_operations_log` before the first INSERT in any new session.

### Correct INSERT pattern

```python
import psycopg2, json
from datetime import datetime, timezone

conn = psycopg2.connect(host='127.0.0.1', user='postgres', database='ecosystem_central')
cur = conn.cursor()
cur.execute("""
    INSERT INTO system_operations_log
    (timestamp, subsystem, action_type, status, payload)
    VALUES (%s, %s, %s, %s, %s)
""", (
    datetime.now(timezone.utc),
    'dealsdesk.grader',
    'grade_infra_local_cron',
    'idle',  # or 'success' / 'failure' / 'graded'
    json.dumps({'graded': 0, 'reason': 'queue_empty'})
))
conn.commit()
```

### Subsystem naming convention

| Subsystem | Used by |
|-----------|---------|
| `dealsdesk.grader` | grade_infra_local, deal_grader, enhanced_deal_grader |
| `dealsdesk.scraper` | ai_inference_deal_hunter, scrapfly_ebay_flips, craigslist scrapers |
| `dealsdesk.financial` | settle_deal_sale, reinvest_profit, flip_ledger writers |
| `infrastructure.searxng` | SearXNG outage events |
| `infrastructure.<service>` | postgresql, redis, a2a-hub outages |
| `dealsdesk.cron` | dealsdesk-cycle, dealsdesk-daily, dealsdesk-weekly |

## Healthy State Reference (Aug 26, 2026 baseline)

- 258 `infra_sourcing` listings in marketplace_listings
- 222 graded + 1 completed = 86% graded
- 31 skipped (mostly items without HW indicators or low discount)
- Last intake: 2026-08-26 06:12 (fresh)
- SearXNG: INACTIVE (separate issue, see Cascade impact)

These baselines are what a healthy run should produce. A run that drops below 80% graded, or has zero intake for >7 days, is a regression.

## Related Crons That Depend on SearXNG

If the 6h grader is broken, check these in order:
1. `infra_sourcing_engine.py` — feeds the queue, also uses SearXNG for market prices
2. `deal_grader.py` / `enhanced_deal_grader.py` — same SearXNG dependency, same silent-degradation
3. `category_auction_*.py` — category-specific sweepers, also SearXNG-dependent
4. `x11_price_tracker.py` / `t4_price_tracker.py` — platform price trackers, same pattern

All four should be added to the same pre-flight check pattern when their crons run.
