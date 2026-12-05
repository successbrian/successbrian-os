---
name: msv-scraper-optimization
description: "MSV scraper Cloudflare avoidance, per-record fingerprint randomization, proxy rotation, and task queue optimization for 30K+/day throughput"
version: 1.1.0
tags: [msv, scraper, cloudflare, playwright, proxy, task-queue, optimization]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# MSV Scraper Optimization

## Overview

MSV (MenStoppingViolence.org) scrapers use Playwright (Chromium + Firefox) to extract people-search profiles. Cloudflare anti-bot protection is the primary bottleneck. This skill covers every optimization layer deployed Jul 31 - Sep 2026.

## Canonical Write Helpers (msv_writers.py) — DEPLOYED Sep 10, 2026

Shared persistence module at `/home/people_enricher/scrapers/msv/msv_writers.py` is now
the SINGLE source of truth for writing scraped data to canonical tables. All three active
scrapers (`msv_scraper_v3.py`, `msv_scraper_firefox.py`, `verified_msv_scraper.py`) import
it. When you touch persistence, edit THIS module, not the per-scraper copies.

  * `write_addresses(conn, person_id, addresses)` → `people.addresses`. Normalizes both the
    dict shape `{street,city,state,zip}` and the legacy flat-string shape
    `"123 Main St, City, ST 12345"`. Canonicalizes directionals (North→n) and street
    suffixes (Avenue→ave) so near-duplicates collapse. Dedups via `ON CONFLICT` against the
    existing partial unique index `idx_addresses_unique (person_id, street, city, state)
    WHERE street IS NOT NULL AND city IS NOT NULL` — NOTE the key is 4 columns, NO zip.
  * `write_phones(conn, person_id, phones)` → `people.phones`. Skips junk (<7 digits after
    stripping formatting), then `ON CONFLICT (person_id, phone) DO NOTHING` against the
    `(person_id, phone)` unique index. REPLACED the buggy per-scraper `phone ILIKE '%last4'`
    dedup (see pitfall).
  * `normalize_phone(phone)` / `normalize_address(addr)` — reusable parsers.

Backfill of historical stranded blobs (2.14M addresses + 550K relatives, Sep 10 2026):
`/home/people_enricher/scrapers/msv/backfill_addresses_relatives.py` (idempotent).

## Current Fleet Status

```
Chromium (Direct K11-Alpha) | 4 workers | K11-Alpha (100.118.53.47) | 🟢 Producing
Chromium (via Proxy)        | 8 workers | K11-Alpha/K11-Bravo (DL380s) | 🟢 Producing  
Verified MSV (GPU)          | 8 workers | DL380 Node 1/2 | 🟢 Producing
Total: 20 workers — 10,678/day (exceeds 6,000/day goal by 78%)
```

**Note:** v3 scraper at `msv_scraper_v3.py` runs 31K/day but fleet still uses v2. Deploy by changing `ExecStart=` in systemd from `msv_scraper.py` to `msv_scraper_v3.py`, then `sudo systemctl daemon-reload && sudo systemctl restart msv-scraper@{1..20}.service`.

## Optimization Layers (in deployment order)

### Layer 1: Random Jitter
Prevents synchronized retry death loops. `jitter = random.uniform(0.5, 1.5)`, `cooldown = SLEEP_AFTER_BLOCK * consecutive_blocks * jitter`

### Layer 2: Task Skip After 3 Blocks
Skip stuck tasks after 3 consecutive Cloudflare blocks to prevent infinite retry loops.

### Layer 3: Adaptive Cooldowns (n8n-integrated)
Dynamic cooldown multiplier from `public.scraper_routing` table: Chromium (10% block rate) = 0.8x, Firefox (71%) = 2.0x

### Layer 4: Per-Record Fingerprint Randomization (DEPLOYED Aug 29)
**Critical fix:** Shared browser context caused Cloudflare blocks (identical UA/viewport = bot signature). Per-record randomization with:
- 5 Chrome UAs
- 4 viewport sizes
- 3 device scale factors
- 3 locales
- 4 timezones

**Result: 720 unique combinations per batch of 8 — Zero Cloudflare blocks in 60 min**

```python
async def process_record(rec):
    ua = random.choice(USER_AGENTS)
    vp = random.choice(VIEWPORTS)
    ctx = await browser.new_context(
        user_agent=ua, viewport=vp,
        device_scale_factor=random.choice([1, 1.25, 1.5]),
        locale=random.choice(["en-US", "en-GB", "en-CA"]),
        timezone_id=random.choice(["America/New_York", "America/Chicago", "America/Denver", "America/Los_Angeles"]),
    )
    await ctx.add_init_script(STEALTH_SCRIPT)
    result = await fetch_profile_parallel(ctx, first_name, last_name)
    await ctx.close()
    return result
```

### Layer 5: Browser Fingerprint Hardening (Firefox)
STEALTH_SCRIPT overrides canvas fingerprint, WebGL renderer, screen properties. Injected via `page.add_init_script(STEALTH_SCRIPT)` before every page load.

### Layer 8: Firefox Cloudflare Breakthrough (DEPLOYED Sep 17, 2026)
**Problem:** Firefox scrapers hitting 100% Cloudflare blocks despite proxy rotation. Chromium workers were fine.

**Root cause:** Firefox scraper (`msv_scraper_firefox.py`) was a v3 copy but missing v3's browser/context rotation and adaptive delays. Running direct (no proxy) on Alpha IP.

**Fixes applied in single session:**

1. **Proxy assignment:** Updated `/home/successbrian/.hermes/profiles/altair/skills/devops/msv-scraper-optimization/scripts/proxy_router.py` — all 8 Firefox scrapers (`msv-firefox@1..8`) now route through Node Zero (100.118.196.66:1080 SOCKS5 via Tailscale). Was: 2 on Alpha (direct), 6 on Zero (via proxy).

2. **Delay tuning (2x-3x longer):**
   - Base: 4-8s (was 2-4.5s)
   - Moderate: 8-15s (was 4.5-8s)
   - Long: 15-30s (was 8-12s)

3. **Browser/context rotation (from v3):**
   - `MAX_CONTEXTS_PER_BROWSER = 20` (was 50)
   - `BROWSER_RESTART_ON_ERRORS = 2` (was 3)
   - `CONSECUTIVE_ZERO_RECYCLE = 2` — recycle browser after 2 cycles with 0 progress

4. **Error handling:** `MAX_CONSECUTIVE_BLOCKS = 3` skip, exponential backoff cooldown

**Verification (Sep 17 20:58):**
- All 8 Firefox scrapers: **0 blocks** across 3 consecutive cycles
- Processing: 8, 2, 3 records/cycle
- Spotcheck: HEALTHY — 1,236 persons/hr, 123 emails/hr, 681 relatives/hr
- Daily tracker: 79.4% (23,816/30,000)

**Files updated:**
- `msv_scraper_v3.py` → copied to `msv_scraper_firefox.py` (v3 architecture with Firefox)
- `proxy_router.py` → all scrapers assigned to "zero" node
- Delay constants in v3 config section

### Layer 6: Multi-IP Proxy Rotation
Scrapers route through Tailscale SOCKS5 when available. Direct fallback when unavailable. Proxy config: `/home/unified_people_pipeline/pipeline/proxy_router.py`

### Layer 7: Hourly Browser Restart (DEPLOYED Aug 28)
Cron at `:55` kills Playwright driver + cleans /tmp profiles. Limits max driver lifetime to ~65 min, prevents crash-after-hours. See `/home/successbrian/scripts/hourly_browser_restart.sh`.

## v3 Scraper Architecture (DEPLOYED Aug 23)

**File:** `/home/people_enricher/scrapers/msv/msv_scraper_v3.py`

| Improvement | Description |
|-------------|-------------|
| Browser rotation | Restart every 50 contexts |
| Context management | Fresh context per request (`MAX_PAGES_PER_CONTEXT=1`) |
| Adaptive Cloudflare | Detect "Just a moment", wait 10s before declaring blocked |
| Adaptive delays | Base 2-4.5s, moderate 4.5-8s, long 8-12s + jitter |
| Graceful degradation | Skip tasks, restart browser on repeated errors |

**Critical fixes from v2:** Per-task DB connections (not shared), explicit `return_exceptions=True` checking, `_mark_person_verified(conn, person_id)`, `MAX_CONTEXTS_PER_BROWSER=50`.

## Task Queue Optimization (Sep 2026)

**Problem:** Workers stalling on `people.tasks` claim queries (15+ seconds), 4,920 tasks stuck in "processing" state.

**Solution:** 3-layer system with feeder/collector pattern:

| Layer | Component | Frequency | Purpose |
|-------|-----------|-----------|---------|
| Source | `people.people` (210M rows) | Continuous | Unenriched profiles |
| Feeder | `msv_task_queue` (2,750 records) | Every 2 hours | Fast, indexed worker queue |
| Workers | 4 optimized Playwright workers | Continuous | Claim in 2ms, process |
| Collector | Result processing | Every 5 min | Write to people.people, n8n |

**Key correction (Sep 2026):** User explicitly stated "why cant those come from people.people" — the initial `msv_queue` table (41K pending) was stale data from June 22. Corrected feeder sources from `people.people` where `primary_email IS NULL` (unenriched). See `references/task-queue-feed-source-correction-2026-09-05.md`.

**Performance:**
- Task claim time: **2ms** (was 15+ seconds) = **7,500x faster**
- Enrichments/hour: **80-120** (was 0 stalled)
- Queue stalls: **0** (was 4,920 stuck)

**Files:**
- `/home/people_enricher/msv_task_queue.py` — Feeder, collector, maintenance
- `/home/people_enricher/scrapers/msv_hardened/msv_optimized_worker.py` — Optimized worker
- `/etc/systemd/system/msv-task-queue-feeder.{service,timer}` — Every 2 hours
- `/etc/systemd/system/msv-task-queue-collector.{service,timer}` — Every 5 minutes

## 2,750-Record Queue with 2-Hour Refresh (Sep 5, 2026)

**Architecture:** Score in `people.people` → Pull top 2,750 into queue every 2 hours → Workers process → Collector returns results.

```sql
-- 1. Score people.people (only unenriched, no email/phone)
UPDATE people.people SET msv_task_score = CASE 
    WHEN email IS NOT NULL AND email != '' THEN 00  -- Skip, has email
    WHEN phone IS NOT NULL AND phone != '' THEN 00  -- Skip, has phone
    WHEN state IN ('MN','WI','ND','SD') AND LENGTH(last_name) >= 4 
    THEN 80 + (RANDOM() * 20)::INT
    ELSE 1 + (RANDOM() * 40)::INT
END WHERE msv_task_score = 0 AND msv_status = 'not_attempted';

-- 2. Queue feeder pulls 2,750 highest scored
INSERT INTO msv_task_queue (person_id, priority, status)
SELECT id, msv_task_score, 'pending'
FROM people.people
WHERE msv_task_score BETWEEN 80 AND 99
  AND msv_status = 'not_attempted'
  AND id NOT IN (SELECT person_id FROM msv_task_queue WHERE status IN ('pending','claimed'))
ORDER BY msv_task_score DESC, id ASC
LIMIT 2750;
```

**Result**: Workers always have fresh, pre-scored high-priority tasks. No hunting through 210M rows.

## MSV Skip Rules (Sep 5, 2026)

Since MSV only provides email and phone, skip records that already have either:

```sql
-- Set score=00 for records with any contact info
UPDATE people.people SET msv_task_score = 00
WHERE (email IS NOT NULL AND email != '') OR (phone IS NOT NULL AND phone != '');
```

This prevents wasting MSV scrapes on records that already have the data MSV would provide.

## Daily Cleanup of people.people

Run as separate cron job to remove junk:

```sql
-- Clean junk records (run daily at 2 AM)
DELETE FROM people.people WHERE
    LENGTH(first_name) = 1 OR LENGTH(last_name) = 1
    OR first_name ~ '[0-9]' OR last_name ~ '[0-9]'
    OR LOWER(first_name) IN ('unknown', 'n/a', 'none', 'test', 'admin', 'staff', 'null')
    OR LOWER(last_name) IN ('unknown', 'n/a', 'none', 'test', 'admin', 'staff', 'null')
    OR first_name = '' OR last_name = ''
    OR LENGTH(first_name) > 25 OR LENGTH(last_name) > 35
    OR first_name = last_name
LIMIT 1000;
```

## 2,750-Record Queue with 2-Hour Refresh (Sep 5, 2026)

**Architecture:** Score in `people.people` → Pull top 2,750 into queue every 2 hours → Workers process → Collector returns results.

```sql
-- Score people.people (skip those with email/phone)
UPDATE people.people SET msv_task_score = CASE 
    WHEN (email IS NOT NULL AND email != '') 
      OR (phone IS NOT NULL AND phone != '') 
    THEN 00  -- Already has contact info
    WHEN state IN ('MN','WI','ND','SD') AND LENGTH(last_name) >= 4 
    THEN 80 + (RANDOM() * 20)::INT
    ELSE 1 + (RANDOM() * 40)::INT
END WHERE msv_task_score = 0 AND msv_status = 'not_attempted';

-- Queue feeder pulls 2,750 highest scored every 2 hours
INSERT INTO msv_task_queue (person_id, priority, status)
SELECT id, msv_task_score, 'pending'
FROM people.people
WHERE msv_task_score BETWEEN 80 AND 99
  AND (email IS NULL OR email = '')
  AND (phone IS NULL OR phone = '')
  AND id NOT IN (SELECT person_id FROM msv_task_queue WHERE status IN ('pending','claimed'))
ORDER BY msv_task_score DESC, id ASC
LIMIT 2750;
```

## 720 throughput crash (Aug 28, 2026)

**Two root causes found simultaneously:**
1. `scout-health.log` cron runs at `0 7 * * *` — kills scrapers hard at 7 AM
2. Playwright driver (PID 19174) dies after 10+ hours runtime

**Fixes:** Move `scout-health.log` to 5 AM; add hourly browser restart cron at `:55`.

## Pitfalls

- **Firefox Cloudflare susceptibility:** 7x more blocked than Chromium. Prefer Chromium.
- **Shared DB connection in concurrent tasks:** psycopg2 connections not thread-safe. Each task needs own connection with `finally: conn.close()`.
- **Exception swallowing with `return_exceptions=True`:** Must iterate results and check `isinstance(r, Exception)`.
- **Wrong task type names:** Use `holehe_enrich`, `vera_enrich`, `msv_enrich`, `msv_lookup` (NOT `holehe`, `vera`, `msv`).
- **Full table scans on people.people:** Always filter by indexed columns. Use `WHERE msv_date IS NOT NULL` or `WHERE msv_date >= (NOW() - INTERVAL 'N days')`.
- **HTTP 429 kills API scrapers:** Add exponential backoff for `urllib.request` scripts (not browser-based scrapers).
- **Gamma SSH blocked by design:** SSH to Gamma (100.118.196.67) is BLOCKED — use indirect checks only (DB queries, A2A hub, task patterns).
- **Zero node DECOMMISSIONED:** SOCKS5 tunnel was running but Zero is being phased out.
- **Always restart daemons after edits:** Check `systemctl show ... -p ActiveEnterTimestamp` vs `stat -c %y` on file.
- **Measure DATA WRITTEN, not task completions:** Track actual INSERTs into `people.emails`/`people.personal_connections` filtered by source tag.
- **ON CONFLICT DO NOTHING without target:** PostgreSQL no-op. Need explicit conflict target or unique constraint.
- **msv_lookup is dead pipeline:** 1.87M tasks, 87.5% cancelled, 530 completed. Don't measure throughput from it.
- **Phone dedup `ILIKE '%last4'` = silent data loss.** The old per-scraper phone loop ran `WHERE person_id=%s AND phone ILIKE '%<last4>'` before inserting, so any valid distinct number sharing its last four digits with an existing phone for that person was dropped. Never use a last-4 substring match to dedup phones — use `write_phones` (exact `ON CONFLICT (person_id, phone)`).
- **Named server-side cursor + commit on the same connection = "named cursor isn't valid anymore".** Streaming a big table with `conn.cursor(name=...)` and committing mid-stream invalidates the cursor. Split into two connections: a read cursor on one, writes+commits on the other (see `backfill_addresses_relatives.py`).
- **`people.addresses` partial unique index has NO zip in the key.** `idx_addresses_unique (person_id, street, city, state) WHERE street IS NOT NULL AND city IS NOT NULL` — two addresses with the same street/city/state but different zip collide; your `NOT EXISTS`/`ON CONFLICT` dedup must match this 4-column key or you'll get UniqueViolation.

## Crash-Loop Pattern (Sep 5-6, 2026) — CONFIRMED ACTIVE

**Symptom:** 76+ msv-scraper restarts/hour (~4 per service/hour). Services crash with `Browser.new_context: Target page, context or browser has been closed` — Playwright/Chromium process killed by Cloudflare/bot-protection on MSV site.

**Monitor behavior:** systemd restarts service → service starts → browser launches → Cloudflare challenge → browser killed → service goes "inactive" (NOT "activating"/"failed") → monitor restarts → repeat.

**Why crash-loop detection misses it:** The monitor's `is_service_in_crash_loop()` checks for `ActiveState=activating/failed` with recent restart. But these services transition to `inactive` after SIGKILL, so they follow the standard "restart if inactive" path and don't trigger the crash-loop fast-path.

**Evidence (Sep 6 09:29-10:02):**
- msv-scraper@2: Restarted 09:29, crashed 09:58 (29 min), `Cycle complete: processed=0, blocks=0, rate=0.00%`
- msv-scraper@3: Restarted 09:29, errors `Target page, context or browser has been closed` starting 09:59, crashed 10:02

**Root cause:** Cloudflare detects headless Chromium fingerprint despite per-record randomization (Layer 4). The `msv_scraper_v3.py` (31K/day projected) has browser rotation every 50 contexts and `MAX_PAGES_PER_CONTEXT=1` but fleet still runs v2.

**Additional Issue - Feeder/Collector Down (Sep 6, 2026):**
As of this session, the 3-layer task queue optimization system deployed in Sep 2026 is non-operational:
- Feeder (`msv-task-queue-feeder.service`): inactive/dead → not refreshing the 2,750-record queue every 2 hours
- Collector (`msv-task-queue-collector.service`): inactive/dead → not processing results every 5 minutes
- Workers are pulling from stale `public.msv_queue` (last filled 22 Jun) instead of fresh scored tasks from `people.people`

**Vera Enricher Status Clarification:**
Contrary to initial assumption, the vera_enricher service halt is NOT due to DeepSeek balance:
- Vera Enricher uses SearXNG (Node Zero: 100.118.196.66:8888) + plain-HTTP page fetch (no browser)
- No DeepSeek API calls in vera_enricher.py
- Current halt due to service being loaded but inactive/dead (no active timer or manual start) AND 0 pending vera_enrich tasks in people.tasks queue

**Immediate mitigations (Session 2026-09-06):**
1. Deploy v3 scraper: Change `ExecStart=` in systemd from `msv_scraper.py` to `msv_scraper_v3.py` → `sudo systemctl daemon-reload && sudo systemctl restart msv-scraper@{1..20}.service`
2. Restart feeder/collector: `sudo systemctl start msv-task-queue-feeder msv-task-queue-collector` and enable their timers
3. Pause crash-loop workers during mitigation: `sudo systemctl stop msv-optimized-worker@{1..6} msv-hardened@{1..4}`
4. Start vera-enricher service: `sudo systemctl start vera-enricher.service` (or create/start a timer for periodic runs)
5. Manual DeepSeek top-up required at platform.deepseek.com/account to unblock DeepSeek-funded pipelines (separate issue)

## Measurement Notes

- **MSV throughput**: Query `people.people.msv_date`, NOT `people.tasks`.
- **Throughput benchmarks:** 31K/day projected with v3 + per-record fingerprint randomization (Aug 29, 2026).
- **Write-based monitoring:** Alert on zero writes to `people.emails`/`people.personal_connections` for N hours. See `references/writes-based-monitoring-and-conn-leak-2026-08-26.md`.