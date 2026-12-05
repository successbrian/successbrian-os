# Infra Grader — "Graded 0 items" Is Ambiguous (Race vs Idle)

## The Pitfall

The local infra grader (`grade_infra_local.py`) and the 24/7 DealsDesk agent BOTH
consume the same `grading_queue` table in `ecosystem_central`. When they run
near-simultaneously, the 24/7 agent usually wins the race:

- 24/7 agent scans hourly (full scan cycle).
- Infra grader fires every 6h (profile cron `jobs.json`).
- Sourcing engine (`infra_sourcing_engine.py`) pushes batches at irregular times.

Result: the sourcing engine pushes N fresh `infra_sourcing` items, the 24/7 agent's
grading pass claims+grades them within ~60s, and the local grader — running a
fraction later — finds the queue already drained and prints **"Graded 0 items"**
even though infra items WERE present and got graded moments earlier.

**Do NOT treat "Graded 0 items" as proof of true idle** without checking recent
queue activity. Verified Aug 21 06:06 CDT: grader printed "Graded 0 items" twice,
yet 6 fresh items (Tesla T4 x2, RTX A2000, Micron DDR3 ECC, Gigabyte NVMe, ASUS
Ryzen 5950X system) were graded in the same minute by the concurrent agent.

### Third case: staggered sourcing burst → drain loop (Verified Aug 24)

The sourcing engine (`infra_sourcing_engine.py`) pushes items in **staggered
bursts**, not a single batch. During one Aug 24 run, `created_at` timestamps were
06:27:10, 06:27:11, 06:27:39, 06:27:40, 06:27:46 … — items kept landing *while the
grader was running*. The first grader invocation returned "Graded 0 items" because
the queue was momentarily empty at that exact instant; a second run graded 3, a
third graded 5, a fourth graded 6. The 24/7 agent was NOT the racer this time —
the queue simply hadn't filled yet.

**Drain-loop recovery:** after a "Graded 0 items" result, re-check pending count.
If pending items exist (fresh timestamps), re-run the grader until pending hits 0
rather than reporting idle. One-shot runs under-report badly during a sourcing burst.

```bash
python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py
# then:
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c \
  "SELECT COUNT(*) FROM grading_queue gq JOIN marketplace_listings ml ON gq.listing_id = ml.id \
   WHERE gq.status='pending' AND ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing');"
# > 0 → re-run grader; == 0 → truly drained
```

## Diagnostic Queries

```sql
-- Recent queue activity — items graded in the last ~2 min = race, not idle
SELECT id, listing_id, status, created_at
FROM grading_queue ORDER BY id DESC LIMIT 10;

-- The local grader only touches infra_sourcing rows; the 24/7 agent grades everything
SELECT gq.listing_id, gq.status, ml.scraped_via
FROM grading_queue gq JOIN marketplace_listings ml ON gq.listing_id = ml.id
WHERE gq.status = 'pending';

-- Confirm grading landed on the listings
SELECT id, deal_tier, discount_pct, market_value, price, title
FROM marketplace_listings WHERE id IN (<listing_ids>) ORDER BY id;
```

## Healthy End-State

- `grading_queue` drained (0 `pending`).
- Recent items show `graded` status with proper `deal_tier` on their listings.
- "Not Working"/"for parts" GPU cards skipped — `calculate_salvage` subtracts 300
  for `not working`, so a $450 parts-only Tesla T4 has no flip margin (<10% discount
  → skip). Verified Aug 21: working Tesla T4 graded Steal at $425 while its
  "Not Working" twin was correctly skipped.

## Grader Behavior Notes (`grade_infra_local.py`)

- Query joins `grading_queue` → `marketplace_listings`, filtering
  `gq.status='pending'` AND `ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing')`.
- Skips (marks `status='skipped'`) when: price NULL or <$1, OR title has no
  `hw_indicator` match, OR discount <10%.
- SearXNG price lookup at `http://127.0.0.1:8891/search`; falls back to
  `price * 1.4` when SearXNG returns nothing.
- Salvage bonus/penalty from title keywords (`no ram` +75, `not working` -300, etc.).

### Exact `grading_queue` Schema (`ecosystem_central`)

Before writing queries against this table, verify column names. Common assumption
errors that waste queries:

```sql
\d grading_queue
```
```
 id            bigint  (PK, not null)
 listing_id     bigint  (not null, unique FK → marketplace_listings.id)
 priority       integer (default 5)
 status         varchar(20) (default 'pending')
 claimed_by     varchar(100)
 claimed_at     timestamptz
 started_at     timestamptz
 completed_at   timestamptz
 attempts       integer (default 0)
 max_attempts   integer (default 3)
 error_text     text
 created_at     timestamptz (default now())
```
**NOT on this table:** `graded_at`, `scraped_via`, `scraping_suggested`. The `scraped_via`
column lives on `marketplace_listings`, not on `grading_queue` — the join is required.

### SearXNG Health Check — Diagnostic Path 3

When the grader returns "Graded 0 items", the existing race-vs-idle checks cover two
cases. A **third** case: SearXNG itself is down, which doesn't cause 0 items to be
graded (the grader still runs with `price * 1.4` fallback) but **degrades accuracy**.
Always verify SearXNG health as part of the post-run diagnostic:

```bash
# Is SearXNG responding? (http_code=000 = connection refused / down)
curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8891/search?q=test&format=json
# 200 = healthy; 000 = down

# Is the port actually listening?
ss -tlnp | grep 8891

# Is the process alive (may exist but not listening)?
ps aux | grep '[s]earxng'

# Degraded grading signature — market_value ≈ price * 1.4 with no SearXNG input
SELECT id, title, price, market_value,
       round(market_value / price, 2) AS ratio
FROM marketplace_listings
WHERE scraped_via = 'infra_sourcing'
  AND market_value > 0
  AND ABS(market_value / price - 1.4) < 0.05
  AND created_at > NOW() - INTERVAL '6 hours'
ORDER BY created_at DESC LIMIT 10;
-- ratio ≈ 1.40 → SearXNG fallback was used, not real comps
```

**SearXNG restart pattern (when port not listening but process exists):**
```bash
systemctl list-units --type=service | grep -i searx
# Identify the real unit name, then:
sudo systemctl restart <searxng-unit>
# Fallback if no systemd unit:
kill <pid> && sleep 2 && searxng -w 0.0.0.0:8891 &   # adjust to deployment
```

### PostgreSQL JSON Insert from Terminal — Avoid Bash Quoting Hell

Inserting JSON payloads into `system_operations_log.payload` via bash `psql -c
"...'{\"key\": val}'"` mangles quoting (double quotes stripped by bash, JSON keys
left unquoted). Use a Python/psycopg2 one-liner instead:

```bash
python3 -c "
import psycopg2, json
conn = psycopg2.connect(host='127.0.0.1', user='postgres', database='ecosystem_central')
cur = conn.cursor()
payload = {'graded_items': 0, 'searxng_status': 'down', 'reason': 'lost_race'}
cur.execute(
    'INSERT INTO system_operations_log (subsystem, action_type, status, payload) VALUES (%s, %s, %s, %s)',
    ('infra_grader_cron', 'grade_infra_local', 'success', json.dumps(payload))
)
conn.commit(); conn.close()
"
```

## "pending" Count ≠ Grader Backlog

A raw `SELECT COUNT(*) FROM grading_queue WHERE status='pending'` overstates the
local grader's backlog. The grader only touches `scraped_via IN
('infra_sourcing','manual_infra_sourcing')` rows; rows from other sources (and
empty-title orphans whose `marketplace_listings` join is missing) can sit in
`pending` indefinitely and are correctly ignored. When checking whether the
grader is stuck, always filter by `scraped_via`:

```sql
SELECT q.id, q.listing_id, ml.title, ml.price, ml.scraped_via, q.created_at
FROM grading_queue q JOIN marketplace_listings ml ON ml.id = q.listing_id
WHERE q.status='pending' AND ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing')
ORDER BY ml.price DESC NULLS LAST;
```

Verified Aug 25: 2 empty-title `pending` rows from Aug 24 were unrelated orphans;
the grader left them untouched and graded the 5 real infra items instead.

### Sep 4, 2026 — Drain-loop recovery confirmed in production

First invocation returned "Graded 0 items" (queue momentarily empty during a
sourcing burst from `infra_sourcing_engine.py`). Drained the queue with a follow-up
run 3 seconds later — 2 Tesla T4 items appeared and were graded as Steal (~31.5%
discount). This is the exact drain-loop recovery pattern: re-run the grader after
"Graded 0 items" until `pending` hits 0. See `references/infra-grader-cron-setup.md`
for the full run transcript and DB verification query.

### Sep 5, 2026 — Race condition confirmed; SearXNG healthy

Cron grader ran at ~23:05 CDT, returned "Graded 0 items" (exit 0). Verified:
- 24/7 DealsDesk agent (PID 61316) running since 16:50 — won the race
- SearXNG Docker (port 8891) and webapp (port 8888) both returning 200
- `infra_sourcing_engine.py` actively running (PID 28116, 2h12m elapsed)
- grading_queue: 456 graded, 96 skipped, 0 pending (infra_sourcing + manual)
- Tier dist: STEAL 379, EXCELLENT_DEAL 92, GREAT_DEAL 13, GOOD_DEAL 46, SNATCH 9, REJECTED 10, DROPPED 6
- No A2A alerts for altair

This run confirms the race condition is the primary driver of "Graded 0 items" when
sourcing engine is active and 24/7 agent is healthy. No drain-loop re-run needed
this time — queue truly drained by 24/7 agent.

### Sep 6, 2026 — Race confirmed; Service status + Tier mismatch documented

Cron grader ran at ~14:30 CDT, returned "Graded 0 items" (exit 0). Verified:
- 24/7 DealsDesk agent (`dealsdesk-agent.service`) active, PID 52802
- `infra_sourcing_engine.py` running, PID 31789
- `heartbeat_monitor.py` running, PID 4061
- `dealsdesk-pipeline.service` INACTIVE — expected (24/7 agent supersedes it)
- SearXNG Docker on `127.0.0.1:8891` returning HTTP 200
- grading_queue: 458 graded, 96 skipped, 0 pending (infra_sourcing + manual)
- Tier dist: STEAL 278, DROPPED 145, EXCELLENT_DEAL 62, GOOD_DEAL 44, GREAT_DEAL 14, REJECTED 10, SNATCH 5
- 4 stale TEST listings (Jul 19, "TEST Tesla T4 16GB" etc.) in marketplace_listings outside grading queue

**New finding — Tier naming mismatch:** The grader script writes tier names
(`Insane/Steal/Excellent Deal/Deal`) that do NOT match the production DB enum
(`STEAL/DROPPED/EXCELLENT_DEAL/GOOD_DEAL/GREAT_DEAL/REJECTED/SNATCH`). A different
grader (24/7 agent's `deal_grader.py`) writes the DB enum values. If the 24/7 agent
goes down and this grader picks up slack, its `UPDATE` statements silently fail on
enum mismatch. Verify with:

```sql
SELECT DISTINCT deal_tier FROM marketplace_listings
WHERE scraped_via IN ('infra_sourcing', 'manual_infra_sourcing') AND deal_tier IS NOT NULL;

SELECT e.enumlabel FROM pg_type t JOIN pg_enum e ON t.oid = e.enumtypid
WHERE t.typname = 'deal_tier' ORDER BY e.enumsortorder;
```

**Service status reference table:**

| Service | Expected | If Different |
|---------|----------|-------------|
| `dealsdesk-agent.service` | ✅ active | 24/7 scanner/grader down — escalate |
| `dealsdesk-pipeline.service` | ⚠️ inactive | Normal — legacy, superseded by 24/7 agent |
| `infra_sourcing_engine.py` | ✅ running | No new infra_sourcing items being sourced |
| `heartbeat_monitor.py` | ✅ running | Health monitoring offline |

**Verification commands:**
```bash
# Queue state
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "
  SELECT status, COUNT(*) FROM grading_queue gq
  JOIN marketplace_listings ml ON gq.listing_id = ml.id
  WHERE ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing')
  GROUP BY gq.status"

# Service status (both — don't assume either)
systemctl is-active dealsdesk-agent.service
systemctl is-active dealsdesk-pipeline.service

# Continuous processes
ps aux | grep -E "dealsdesk_agent|infra_sourcing|heartbeat_monitor" | grep -v grep

# SearXNG health (MUST use engines=bing)
curl -s -o /dev/null -w '%{http_code}' \
  "http://127.0.0.1:8891/search?q=test&format=json&engines=bing"

# Tier naming consistency
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "
  SELECT DISTINCT deal_tier FROM marketplace_listings
  WHERE scraped_via='infra_sourcing' AND deal_tier IS NOT NULL"
```

This run confirms: "Graded 0 items" = **healthy idle**. Queue fully drained by 24/7 agent.
No action required. The tier naming mismatch is a latent bug for when the 24/7 agent
is ever down — see `references/infra-grader-diagnostics.md` §4.
