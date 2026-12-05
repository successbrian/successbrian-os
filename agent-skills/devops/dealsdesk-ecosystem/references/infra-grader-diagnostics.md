---
title: Infra Grader Diagnostics — Race Condition, SearXNG Health, Queue Status
author: Altair / DealsDesk
created: 2026-08-27
---

# Infra Grader Diagnostics

Run when `grade_infra_local.py` reports `Graded 0 items` and you need to determine whether that means **idle** (nothing to do) or **lost race** (24/7 agent already processed everything) — or **degraded** (a dependency like SearXNG is down).

## Quick Status Summary

```
$ python3 /home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py
Graded 0 items
```

Four possible causes, checked in order:

| Cause | How to detect | Implication |
|-------|--------------|-------------|
| **Upstream quota starvation** (primary cause as of Aug 31 2026) | `infra_sourcing` source has 0 new listings in 24h+ while other sources (`ebay_browse_api`, `craigslist_scraper`, `jawa_full_sweep_v2`) are actively ingesting; sibling sourcing cron output reports HTTP 429 | `infra_sourcing_engine.py` shares the same eBay app creds as the 24/7 `dealsdesk_agent` — the agent eats the daily Browse API quota, so the 6-hourly sourcing run 429s and pushes 0 items. Grader has nothing to grade. |
| **Lost race** (was primary cause in Aug 2026) | `grading_queue` has 0 `pending` rows; all infra_sourcing items already graded | 24/7 agent is consuming items within hours of ingestion. Nothing for the 6h grader to do. |
| **SearXNG down** | `100.118.196.66:8888/search` returns non-JSON (e.g. `OK` health-check stub) or refused | Grader can't fetch real market prices; falls back to `price * 1.4` (flat 1.4× markup). |
| **Queue schema mismatch** | Script filters `status='pending'` but queue only uses `done`/`graded`/`skipped`/`completed` | The `pending` status is never written — the race is structural, not transient. |

## 0. Upstream Quota Starvation — Sourcing Engine 429s on Shared eBay Creds (Aug 31 2026)

The most common reason the grader has *nothing to do* in late Aug 2026 is **NOT** that the 24/7 agent graded everything first — it's that the **`infra_sourcing` source has stopped producing listings entirely** because its engine is starved of eBay API quota. "Graded 0 items" is a *downstream* symptom; the grader itself is healthy.

### Diagnosis

```sql
-- Is the infra_sourcing SOURCE itself dry? (distinguish from just an empty grading queue)
SELECT MAX(created_at) AS newest_infra_sourcing, COUNT(*) AS total
FROM marketplace_listings WHERE scraped_via='infra_sourcing';
-- If newest is >24h old while other sources are fresh → the SOURCING engine is stalled, not the grader.

-- Are OTHER sources still ingesting? (proves the 24/7 agent is healthy, so the gap is infra_sourcing-specific)
SELECT scraped_via, COUNT(*) AS cnt_24h, MAX(created_at) AS newest
FROM marketplace_listings WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY scraped_via ORDER BY cnt_24h DESC;
-- Healthy: ebay_browse_api / craigslist_scraper / jawa_full_sweep_v2 all fresh.
-- Broken: no `infra_sourcing` row at all in the last 24h.
```

### Root cause (verified Aug 31 2026)

`infra_sourcing_engine.py` hardcodes the **same eBay app credentials** as the 24/7 `dealsdesk_agent.py` (identical `client_id`/`client_secret` — matches `/home/unified_people_pipeline/secrets/ebay_prod.json`). Both share ONE eBay Browse API daily quota. The 24/7 agent runs hourly and burns the quota in early-morning bursts (65–100 listings/hr), so when the 6-hourly `dealsdesk-infra-sourcing` cron fires it gets `HTTP 429` on every search and pushes 0 new listings. The grader then correctly reports `Graded 0 items` because its upstream produced nothing.

### Fingerprints

- Sibling cron job `dealsdesk-infra-sourcing` (job id `6775024c2ead`, altair profile `cron/jobs.json`, `0 */6 * * *`) reports `last_status: ok` yet the DB shows no new `infra_sourcing` rows — the script exits 0 even when every search 429s.
- Cron output `.md` files bury the real result at the BOTTOM (the top ~1600 lines are the dumped skill body). Read the tail and look for the `## Response` / `Result: BLOCKED` section.
- eBay quota resets ~2:00 AM CDT (midnight PDT); the 24/7 agent re-consumes it by ~05:30, so the next sourcing run (12:00) 429s again. The pattern repeats daily until the creds are split.

### Fixes (needs Brian's decision — a separate eBay app requires his dev account)

1. **Clean:** give `infra_sourcing_engine.py` its own eBay app id/secret → independent daily quota.
2. **Cheap:** schedule the sourcing engine shortly after the ~2am quota reset, before the agent's morning scan.
3. **Guard:** pre-flight single probe query; if it 429s, abort with a "quota exhausted" log instead of grinding 72 queries through backoff (~17 min wasted per run).

## 0b. Sourcing/Grader Same-Schedule Race (verified Sep 2 2026)

**Distinct from "lost race"** — here the grader is NOT beaten by the 24/7 agent; it fires *too early* and finds an empty queue because the **sourcing engine hasn't finished pushing yet**.

- `dealsdesk-infra-sourcing` (`0 */6 * * *`) and `dealsdesk-grade-infra-local` (`0 */6 * * *`) share the SAME schedule. The sourcing engine runs ~72 search queries with backoff and takes **~10+ min** to push its first listings (timestamps observed 06:10:34→06:11+), while `grade_infra_local.py` completes in ~1 sec at the top of the hour → `Graded 0 items`.
- Result: freshly-sourced items sit `status='pending'` for up to 6h (until the next `grade-infra-local` run) unless `dealsdesk-grade-infra` (`deal_grader.py`, `0 */2 * * *`) picks them up at the +2h mark.
- **Detect:** run grader → `Graded 0 items`, then immediately re-run → it grades N items. Or check: `SELECT COUNT(*) FROM grading_queue gq JOIN marketplace_listings ml ON gq.listing_id=ml.id WHERE gq.status='pending' AND ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing');` — nonzero means a race, not idle.
- **Fix (needs no eBay creds):** offset the grader ~15 min after sourcing, e.g. `15 */6 * * *` (06:15/12:15/18:15/00:15), or chain it to run after `infra_sourcing_engine.py` exits.

**Secondary: `hw_indicators` gap** — items titled `Intel E5-2697v2 ...` (no literal "xeon") and `... PC3 ECC ...` (no "12800" / non-contiguous "ddr3 ecc") get `skipped` even though they're server CPUs/RAM. Add `'e5-'` and `'pc3 ecc'` to `hw_indicators` in `grade_infra_local.py` if these matter.

## 1. Lost Race — 24/7 Agent Eats All the Work

### Diagnosis Query

```sql
-- How many infra_sourcing items are already graded vs ungraded?
SELECT
  CASE WHEN ml.deal_tier IS NULL OR ml.deal_tier=''
       THEN 'UNGRADED' ELSE 'GRADED' END AS state,
  COUNT(*) AS cnt
FROM marketplace_listings ml
WHERE scraped_via = 'infra_sourcing'
GROUP BY state;

-- Are items from the last 24h still ungraded?
SELECT COUNT(*) AS ungraded_24h
FROM marketplace_listings
WHERE scraped_via='infra_sourcing'
  AND created_at > NOW() - INTERVAL '24 hours'
  AND (deal_tier IS NULL OR deal_tier='')
ORDER BY created_at DESC;

-- What statuses does the grading_queue actually hold?
SELECT gq.status, COUNT(*) AS cnt, MAX(gq.created_at) AS latest
FROM grading_queue gq
JOIN marketplace_listings ml ON ml.id = gq.listing_id
WHERE ml.scraped_via='infra_sourcing'
GROUP BY gq.status
ORDER BY gq.status;
```

### Expected Result When 24/7 Agent Is Active
- 0 ungraded infra_sourcing items of any age
- `grading_queue` statuses: `done` (thousands), `graded` (hundreds), `skipped` (dozens), `completed` (1)
- Newest graded items created within minutes — proving the 24/7 agent is live

### Known Queue Statuses (Aug 2026)

```sql
-- Full schema (verified Aug 27 2026): status varchar(20) DEFAULT 'pending'
SELECT status, COUNT(*) FROM grading_queue GROUP BY status;
-- Observed Aug 27: done(26343) | graded(491) | skipped(5571) | completed(1) | pending(0)
```

**`pending` IS the schema default — it is NOT absent.** The local grader (line ~58) filters `WHERE gq.status = 'pending'`, which is a valid default value. The queue simply holds **0 rows in `pending`** at any moment because items are flipped to `done`/`graded`/`skipped` within the same cycle. So "Graded 0 items" is a *transient empty queue*, not a structural filter bug.

### Status Setter Fingerprint (who processed each row)

Attribute queue activity to the right process via `completed_at` — the 24/7 agent sets it, the infra grader does not:

```sql
SELECT status, COUNT(*), MAX(completed_at) AS last_completed, MAX(created_at) AS latest
FROM grading_queue GROUP BY status ORDER BY 2 DESC;
```

- `status='done'` → set by the **24/7 agent** (`dealsdesk_agent.py`), which **populates `completed_at`**
- `status='graded'` → set by **`grade_infra_local.py`** (line 99), which **leaves `completed_at` NULL**
- `status='skipped'` → set by `grade_infra_local.py` (lines 72/77/92), also NULL `completed_at`

So a `graded` row with NULL `completed_at` is the 6-hourly grader's own output (proving it DOES run and find items across its cycles); a `done` row with a fresh `completed_at` is the 24/7 agent winning the race. Healthy state = `dealsdesk-agent.service` `active` + 0 `pending` rows + steady `marketplace_listings` ingestion (~370/24h, ~70/6h).

### Column Gotchas (verified Aug 27 2026)

- `scraped_via` lives on **`marketplace_listings`**, NOT `grading_queue` — `SELECT ... FROM grading_queue WHERE scraped_via=...` errors. Join on `grading_queue.listing_id = marketplace_listings.id`.
- The completion timestamp column is **`completed_at`** — there is no `graded_at` column (writing `WHERE graded_at IS NULL` errors: `column "graded_at" does not exist`; hint points at `grading_queue.created_at`, which is the *enqueue* time, not the *completion* time).

**Full `grading_queue` schema (verified via `\d grading_queue`, Aug 31 2026):**

| Column | Type | Default |
|--------|------|---------|
| `id` | bigint (PK) | `nextval('grading_queue_id_seq')` |
| `listing_id` | bigint (NOT NULL, UNIQUE) | — |
| `priority` | integer | `5` |
| `status` | varchar(20) | `'pending'` |
| `claimed_by` | varchar(100) | NULL |
| `claimed_at` | timestamptz | NULL |
| `started_at` | timestamptz | NULL |
| `completed_at` | timestamptz | NULL |
| `attempts` | integer | `0` |
| `max_attempts` | integer | `3` |
| `error_text` | text | NULL |
| `created_at` | timestamptz | `now()` |

Stuck-queue diagnosis: a row `claimed_at`/`started_at` set but `completed_at` NULL with `attempts >= max_attempts` is a job that exhausted retries; `error_text` holds the last failure. `idx_grading_queue_claimed_by` and `idx_grading_queue_status_priority` exist for the claim/priority queries.
- `dealsdesk-pipeline.service` being `inactive` is **expected** (legacy secondary). The canonical service is `dealsdesk-agent.service` (must be `active`). Check: `systemctl is-active dealsdesk-agent.service` + `ps aux | grep dealsdesk_agent`.

## 2. SearXNG Health Check — Daemons vs. Web App

> ⚠️ **CORRECTION (verified live Aug 31 2026):** The grader now targets **Docker SearXNG on `127.0.0.1:8891`**, NOT the node reverse-proxy on `100.118.196.66:8888`. Live check this session:
> - `curl -s -m 10 "http://127.0.0.1:8891/search?q=test&format=json"` → **HTTP 200** (real SearXNG, healthy)
> - `curl -s -m 10 "http://127.0.0.1:8888/search?q=test&format=json"` → **HTTP 000 connection-refused** — the old node proxy is now DEAD, it no longer even returns the `OK` health stub
> - `grade_infra_local.py` `searxng_search()` (top of file) hardcodes `http://127.0.0.1:8891/search?q=...&format=json&engines=bing`
>
> The 8888/8889 port-sweep table below is **historical from Aug 27** and now misleading. Treat `127.0.0.1:8891` as the current canonical endpoint; verify with the curl above before trusting any older 8888/8889 guidance.

> ⚠️ **CORRECTION (verified live Sep 1 2026) — probe with `engines=bing`, NOT the default engine.** The grader's `searxng_search()` hardcodes `&engines=bing`. This session the DEFAULT-engine probe on 8891 (`?q=test&format=json`) **timed out** (HTTP 000 after 3/10/20s) because the default engine (DuckDuckGo) is CAPTCHA'd/hanging — a FALSE "SearXNG is down" signal. But the grader's actual query returns fast:
> - `curl -sS -m 12 "http://127.0.0.1:8891/search?q=ryzen&format=json&engines=bing"` → **HTTP 200 in 0.26s** with real `results` (grader is healthy)
> - `curl -sS -m 12 "http://127.0.0.1:8891/search?q=ryzen&format=json"` → **HTTP 000 timeout** (DuckDuckGo CAPTCHA hang; NOT used by the grader)
>
> **Rule:** when verifying SearXNG health *for the grader*, always append `&engines=bing`. The default-engine probe reports a false outage. The container (`searxng-alpha`, `0.0.0.0:8891->8080`) can be `Up` and listening while the default-engine search hangs — so a passing `docker ps` + listening port is NOT sufficient proof either way; only the `engines=bing` curl is authoritative.

### The Critical Distinction
SearXNG **worker daemons** (systemd services) running does NOT mean the SearXNG **web search HTTP API** is serving. In Aug 2026 on K11 Alpha, all worker daemons were active but the web app was not listening on any port — causing silent `ConnectionRefusedError` and fallback to the 1.4× markup.

### Check 1: Worker Daemons (systemd)

```bash
systemctl list-units --type=service --state=running | grep -i searxng
```
Look for: `searxng-worker`, `searxng-worker2`, `searxng-results-bridge`, `searxng-name-resolver`, `lead-scraper`, `people-enricher`

**These running = workers are ready to consume scrape jobs. Does NOT confirm the search API is up.**

### Check 2: HTTP Search Endpoint (the real test)

```bash
# The SearXNG webapp on K11 Alpha is served via a node reverse-proxy on the
# EXTERNAL IP 100.118.196.66:8888, NOT on localhost.
# 127.0.0.1:8888 returns "OK" (health-check stub) — it is NOT SearXNG.
# 127.0.0.1:8889 is connection-refused (nothing listens there).

# Correct check — query the external IP directly:
curl -sS "http://100.118.196.66:8888/search?q=test&format=json" | head -c 200

# Port sweep — probe both localhost AND the external IP:
for host in 127.0.0.1 100.118.196.66; do
  for port in 8888 8889 8890 8891 8080 8000 4000 8081 8090; do
    code=$(curl -sS -o /dev/null -w "%{http_code}" \
      "http://${host}:${port}/search?q=test&format=json" 2>/dev/null)
    body=$(curl -sS "http://${host}:${port}/search?q=test&format=json" 2>/dev/null | head -c 60)
    echo "${host}:${port} -> http=${code} body='${body}'"
  done
done
```

### Interpreting Results

| Result | Meaning | Action |
|--------|---------|--------|
| `100.118.196.66:8888` → 200 with JSON (has `"results": [`) | SearXNG web app is serving — grader can price items | Nothing to fix |
| `127.0.0.1:8888` → 200 with `OK` (plain text) | Node health-check stub, NOT SearXNG | Use external IP instead |
| `127.0.0.1:8889` → `Connection refused` | Nothing listens on 8889 (expected — dead port) | Do NOT use 8889; use 8888 on external IP |
| `100.118.196.66:8888` → `Connection refused` | SearXNG webapp truly down | Restart the webapp service |
| `127.0.0.1:8889` → `404 Not Found` | Something IS listening but not SearXNG | Check what service owns the port (`ss -tlnp`) |
| All targets return `OK` or refused | SearXNG web app is fully down | Restart the SearXNG webapp service |

### Finding the Real SearXNG Service

```bash
# The SearXNG webapp is bound to *:8888 via a node reverse-proxy (PID 28021):
ss -tlnp | grep 8888
# → *:8888   users:(("node",pid=28021,fd=21))

# Try the external IP — localhost may return a health-check stub:
curl -sS "http://100.118.196.66:8888/search?q=test&format=json" | head -c 60
# → {"query": "test", "number_of_results": ...}  ← real SearXNG JSON

# The actual SearXNG engine processes:
ps aux | grep '[s]earxng'
# → root 54017 searxng  (webapp process)
# → root 55236 searxng worker-1  (search worker)

# What services are SearXNG-related?
systemctl list-unit-files | grep -i searx

# Check for the native webapp service (MASKED — do not try to unmask):
systemctl status searxng-native.service
# → Loaded: masked (Reason: Unit searxng-native.service is masked.)
```

> ✅ **Verified Aug 27 2026:** The canonical SearXNG search endpoint for graders is `http://100.118.196.66:8888/search` (external IP). The `searxng-native.service` is **masked** (points to `/dev/null`); the webapp is served by a `node` reverse-proxy on `*:8888` that distinguishes localhost (health stub "OK") from the external interface (real SearXNG JSON). See `references/searxng-endpoint-discovery.md` for the full port-discrimination technique.

### What Breaks When SearXNG Is Down

The `searxng_search()` function in `grade_infra_local.py` (line 11) catches all exceptions and returns `None`. The caller then falls back to:

```python
mkt = searxng_search(title[:60])
if not mkt:
    mkt = float(price) * 1.4   # flat 1.4× markup, no market validation
```

This means grading still "works" (items get a tier) but with **no real market price validation** — the 1.4× multiplier is arbitrary. This produces false tier assignments (Insane/Steal/Deal tiers based on a guessed price, not actual sold comps).

## 3. A2A Hub — 0 Agents Registered Diagnostic

### Check

```bash
curl -s http://127.0.0.1:18087 -X POST \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}' | python3 -m json.tool
```

### Interpreting "agents": {}

```json
{"jsonrpc": "2.0", "result": {"agents": {}}, "id": 1}
```

The A2A Hub service is running (port 18087 responds) but **no agents have registered**. Causes:

1. Agents' `A2A_HUB` config points to the wrong URL (e.g. old Node Zero `100.118.196.66:18087` instead of `127.0.0.1:18087`)
2. Agents are configured but haven't sent their registration heartbeat
3. Bridge services (`a2a-agent-bridge`, `altair-a2a-bridge`) are running but not routing registrations

**Verify agent config:**
```bash
grep -rn "18087\|A2A_HUB\|a2a_host" /home/dealsdesk/config/dealsdesk.yaml \
  ~/.hermes/profiles/*/config.yaml 2>/dev/null
```

## 4. Tier Naming Mismatch — Script Writes Values Not in DB Enum (Sep 6, 2026)

**Critical pitfall:** `grade_infra_local.py` writes tier names that do NOT match the `deal_tier`
values actually stored in `marketplace_listings`. The script's tier labels:

```python
if discount >= 40: tier = "Insane"
elif discount >= 25: tier = "Steal"
elif discount >= 20: tier = "Excellent Deal"
elif discount >= 10: tier = "Deal"
```

But the production DB contains these tier values (verified Sep 6, 2026):

| DB tier value | Count |
|---------------|------|
| STEAL | 278 |
| DROPPED | 145 |
| EXCELLENT_DEAL | 62 |
| GOOD_DEAL | 44 |
| GREAT_DEAL | 14 |
| REJECTED | 10 |
| SNATCH | 5 |

The script writes `Insane/Steal/Excellent Deal/Deal` (space-separated, mixed case) while the DB
uses `STEAL/DROPPED/EXCELLENT_DEAL/GOOD_DEAL/GREAT_DEAL/REJECTED/SNATCH` (uppercase, underscore).
A different grading process (likely the 24/7 agent's embedded grader, `deal_grader.py`) is writing
the DB enum values.

### Why This Matters

If the 24/7 agent ever goes down and the 6-hourly `grade_infra_local.py` grader picks up the
slack, it will issue `UPDATE marketplace_listings SET deal_tier = 'Insane'` — but `Insane` is NOT
in the `deal_tier` column's enum. The UPDATE will **silently fail** (no error raised, the row is
not updated, the grading_queue row is still marked `graded`), producing items with stale or NULL
deal_tier values. This breaks downstream procurement reporting and tier-based filtering.

### Detection

```sql
-- Check what tier values exist in the DB
SELECT DISTINCT deal_tier FROM marketplace_listings
WHERE scraped_via IN ('infra_sourcing', 'manual_infra_sourcing') AND deal_tier IS NOT NULL;

-- Check if the script's tier names exist (they should NOT)
SELECT COUNT(*) FROM marketplace_listings WHERE deal_tier IN ('Insane', 'Excellent Deal', 'Deal');
-- If this returns >0, the script has written non-enum values
```

### Fix

Align `grade_infra_local.py`'s tier names with the DB enum values:
`Insane→SNATCH, Steal→STEAL, Excellent Deal→EXCELLENT_DEAL, Deal→GOOD_DEAL`
(or whatever mapping the 24/7 agent uses). Verify the enum with:
```sql
SELECT t.typname AS enum_type, e.enumlabel AS enum_value
FROM pg_type t JOIN pg_enum e ON t.oid = e.enumtypid
WHERE t.typname = 'deal_tier' ORDER BY e.enumsortorder;
```

### Current Impact

**None** — the grader finds 0 pending items every run (continuous 24/7 agent drains the queue
first), so the script's UPDATE statements never fire. But this is a latent bug that will surface
if the 24/7 agent is ever down.

## 5. Service Status — dealsdesk-pipeline.service Inactive Is Expected

During the Sep 6, 2026 run, `dealsdesk-pipeline.service` was `inactive` while
`dealsdesk-agent.service` was `active`. This is **expected and correct** — the 24/7 agent
supersedes the legacy pipeline service.

| Service | Expected | If Different |
|---------|----------|-------------|
| `dealsdesk-agent.service` | ✅ active | 24/7 scanner/grader down — escalate |
| `dealsdesk-pipeline.service` | ⚠️ inactive | Normal — legacy secondary, superseded |
| `infra_sourcing_engine.py` | ✅ running (PID) | No new infra_sourcing items |
| `heartbeat_monitor.py` | ✅ running (PID) | Health monitoring offline |

**Key check:** Always verify `dealsdesk-agent.service` is active, NOT `dealsdesk-pipeline.service`.
The pipeline service being inactive is a red herring; the grader is driven by the 24/7 agent.

## 6. Stale TEST Listings Outside Grading Queue

4 items from Jul 19, 2026 (titled "TEST Tesla T4 16GB", "TEST RTX A2000 12GB", etc.) exist
in `marketplace_listings` with `deal_tier` already set but NO corresponding `grading_queue` entry.
These are test artifacts that were manually seeded and never queued. They are harmless but
clutter DB scans. They can be safely ignored or cleaned up.

```sql
-- Find items in marketplace_listings NOT in grading_queue
SELECT ml.id, ml.title, ml.created_at, ml.deal_tier
FROM marketplace_listings ml LEFT JOIN grading_queue gq ON ml.id = gq.listing_id
WHERE ml.scraped_via='infra_sourcing' AND gq.id IS NULL;
```

## 4. Post-Run DB Verification

After running the grader, confirm nothing changed if 0 items were graded:

```sql
-- Before and after counts should be identical
SELECT deal_tier, COUNT(*) FROM marketplace_listings
WHERE scraped_via='infra_sourcing' GROUP BY deal_tier ORDER BY COUNT(*) DESC;
```
