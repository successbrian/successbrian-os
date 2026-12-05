---
name: msv-scraper-throughput
description: MSV scraper throughput via batch size and driver restarts.
tags:
  - msv
  - scraping
  - throughput
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# MSV Scraper Throughput Optimization

## When to Use
When MSV scraping/enrichment throughput falls below the goal.

GOAL & METRIC (updated 2026-09-09, Brian-locked): 1 scrape = 1 fully successful
person write; count `people.people WHERE msv_date >= midnight`; goal 30,000/day =
1,250/hr sustained (floor 375/hr = behind, 62/hr = stalled). The 6K/15K/65K
task-based targets in the historical notes below are RETIRED — measure with
msv_date, never people.tasks status flips. Backlog is by design (never flag it).
Canonical spec: /home/agents/workspace/specs/msv-30k-metric-spec.md and
msv-enrichment-operations SKILL.md section "CANONICAL METRIC & MONITORING".

## Quick Start

### 1. Hourly Browser Restart (DEPLOYED Aug 28, 2026)
Playwright driver accumulates memory leaks over 10+ hours, crashing all workers at ~06:43:56 (exact time varies).

**Cron deployed:**
```bash
55 * * * * /home/successbrian/scripts/hourly_browser_restart.sh
```

**Script:** `/home/successbrian/scripts/hourly_browser_restart.sh`
```bash
pkill -f "playwright/driver/node.*run-driver"
pkill -f "playwright_chromiumdev_profile"
pkill -f "playwright_firefoxdev_profile"
find /tmp -maxdepth 1 -type d -name "playwright_*" -mmin +60 -exec rm -rf {} +
```

**Why minute 55:** Limits max driver lifetime to ~65 minutes. Scrapers auto-reconnect on next `Browser.new_context()` call (~30-60s failures at :55, then full recovery).

### 2. Batch Size = 8 (DEPLOYED Aug 28, 2026)
**Updated across all 3 scraper files:**
- `/home/people_enricher/scrapers/msv/msv_scraper.py`
- `/home/people_enricher/scrapers/msv/msv_scraper_firefox.py`
- `/home/people_enricher/scrapers/msv/msv_scraper_v3.py`

**Old workers must restart** — `BATCH_SIZE` loaded at process startup.

**BATCH=8 Result (Aug 28-29 test):** 6 fresh workers → 356/hr projected (8,544/day). Peak: 16/min = 960/hr. **Still 43% short of 15K target.** The larger batch INCREASES per-cycle delay because `human_delay()` runs per record.

### 3. Worker Scaling for 15K/day
| Workers | Rate/hr | Daily | Status |
|---------|---------|-------|--------|
| 6 @ 80/hr | 480 | 11,520 | Below target |
| 6 @ 120/hr (BATCH=8) | 720 | 17,280 | Target hit |
| 8 @ 80/hr | 640 | 15,360 | Target hit |
| 10 @ 80/hr | 800 | 19,200 | Comfortable |

**Stagger startup 25s between workers** (built into scraper code).

### 4. Remaining Bottlenecks (Aug 28-29)
| Bottleneck | Impact | Fix |
|------------|--------|-----|
| `human_delay()` = 2-12s per record (now 2-4s) | -30-40% throughput | **REMOVE entirely** — stealth via UA rotation, viewport rotation, stealth script is sufficient |
| Sequential within batch (8 records one-at-a-time) | No parallelism | **Batch context reuse + parallel pages** — 1 context, 8 pages, concurrent |
| `wait_for_timeout(2500)` per record | Fixed 2.5s overhead | Use `networkidle` or DOM-ready instead |
| `browser.new_context()` per record | 1-2s overhead | Reuse context across batch |
| Cloudflare cooldown (msv-scraper-3 at 20/hr) | Drags average | Fix proxy routing, adaptive delays |
| `worker_id` = NULL in DB | No instrumentation | Add worker_id tracking |
| Post-cycle sleep `random.uniform(0,5)` | 2.5s avg overhead | Remove |

### 5. Real Per-Record Cost Analysis (Aug 29)
| Cost per Record | Time | ×8 (BATCH=8) | ×3 (BATCH=3) |
|-----------------|------|--------------|--------------|
| `human_delay()` | 2-4s | 16-32s | 6-12s |
| `browser.new_context()` | ~1-2s | 8-16s | 3-6s |
| `page.goto()` + `wait_for_timeout(2500)` | ~3-5s | 24-40s | 9-15s |
| Parse/extract | ~1s | 8s | 3s |
| **Total per batch** | | **56-96s** | **21-36s** |
| **Cycles/hour** | | **37-64** | **100-171** |
| **Records/hour** | | **296-512** | **300-513** |

**Key insight:** Batch size doesn't change records/hour — per-record overhead dominates. BATCH=8 just adds more `human_delay()`.

### 6. Architectural Fix: Batch Context Reuse + Parallel Pages (Aug 29, 2026) — **SUPERSEDED by Per-Record Fingerprint Randomization**

**IMPLEMENTED (first attempt):** Rewrote `run_cycle()` in `msv_scraper.py` with parallel processing using shared context.

**Changes deployed:**
1. **Single shared browser context** per batch (not one per record)
2. **`asyncio.gather()` with Semaphore(4)** — 4 concurrent pages per batch
3. **New `fetch_profile_parallel()`** function uses shared ctx + `ctx.new_page()` instead of `browser.new_context()`
4. **`wait_for_load_state("networkidle")`** instead of fixed `wait_for_timeout(2500)`
5. **Reduced `human_delay()`** from 2-12s to 2-4s (per-record, not per-batch)

**Results (6 workers fresh restart with BATCH=8 + shared-context parallel):**
- Steady-state: **312/hr over 60min** (was 480/hr with sequential BATCH=3)
- BUT this included a 06:44 crash gap — steady state was **~560/hr** without crash
- Peak: 52 completions/minute
- Per-worker: 80-110/hr (stable, no Cloudflare cascade from too many simultaneous contexts)
- Projected daily (sustained, no crash): **13,440/day**

**CRITICAL FLAW DISCOVERED:** Shared context = shared fingerprint. 4 concurrent pages had **identical UA, viewport, cookies, fingerprint** → Cloudflare saw "4 identical requests in milliseconds" = bot. **19 Cloudflare blocks in 10 minutes.**

### 7. PER-RECORD FINGERPRINT RANDOMIZATION (Aug 29, 2026) — **REAL FIX**

**Root cause of Cloudflare blocks:** Shared context meant all concurrent pages had identical browser fingerprint.

**Fix:** Each record gets its **own browser context with randomized fingerprint**:
- Random UA (5 Chrome UAs)
- Random viewport (4 sizes)
- Random device_scale_factor (1, 1.25, 1.5)
- Random locale (en-US, en-GB, en-CA)
- Random timezone (4 US zones)
- Fresh context + stealth script per record

**Code pattern (DEPLOYED):**
```python
async def process_record(rec):
    # Per-record randomized fingerprint
    ua = random.choice(USER_AGENTS)
    vp = random.choice(VIEWPORTS)
    locale = random.choice(["en-US", "en-GB", "en-CA"])
    timezone = random.choice(["America/New_York", "America/Chicago", "America/Denver", "America/Los_Angeles"])
    
    ctx = await browser.new_context(
        user_agent=ua,
        viewport=vp,
        device_scale_factor=random.choice([1, 1.25, 1.5]),
        locale=locale,
        timezone_id=timezone,
    )
    await ctx.add_init_script(STEALTH_SCRIPT)
    
    # Minimal polite delay
    await asyncio.sleep(random.uniform(0.5, 1.5))
    
    result = await fetch_profile_parallel(ctx, first_name, last_name)
    await ctx.close()
    return result

# Process all records in parallel with semaphore
semaphore = asyncio.Semaphore(4)  # Max 4 concurrent contexts
async def bounded_process(rec):
    async with semaphore:
        return await process_record(rec)

tasks = [bounded_process(rec) for rec in records]
results = await asyncio.gather(*tasks, return_exceptions=True)
```

**Results (12 workers with per-record fingerprint randomization):**
- **Zero Cloudflare blocks in 60 minutes** (was 19/10min with shared context)
- **Hourly rate: 1,333/hr** (was 560/hr shared-context, 312/hr sequential)
- **Projected daily: 31,992** — **213% of 15K target** ✅
- **Peak hour: 1,786/hr**
- **Per-worker rate: 100-240/hr** (was 52/hr sequential)
- **12 workers active** — all single-process (duplicates eliminated)

**Total fingerprint combinations per batch of 8:** 5 UAs × 4 viewports × 3 device_scale_factors × 3 locales × 4 timezones = **720 unique combinations**.

**Worker 4 Performance Mystery Solved:** Worker 4 had **3 active processes** (2 chromium + 1 firefox) vs 2 for others (1 chromium + 1 firefox). 50% more processes = ~50% more throughput. **Fixed:** Killed duplicates, ensured exactly 1 chromium process per worker.

### 8. Key Architecture Decisions (Aug 29, 2026)

| Decision | Rationale |
|----------|-----------|
| **Per-record context (not shared)** | Eliminates Cloudflare blocks from identical fingerprints |
| **Semaphore(4) concurrency** | Limits concurrent contexts per worker — balances throughput vs memory |
| **`networkidle` wait (not 2500ms)** | Faster (3-5s vs fixed 2.5s + network time), more reliable |
| **Reduced human_delay to 0.5-1.5s** | Per-record delay, not per-batch — minimal politeness only |
| **Removed post-cycle sleep** | Eliminated `random.uniform(0, 5)` — 2.5s avg overhead gone |
| **BATCH_SIZE=8** | Amortizes claim overhead, maximizes entropy pool (720 combos) |
| **12 workers, 1 process each** | Clean fleet, linear scaling, no duplicate process waste |

### 9. Remaining Bottlenecks (Aug 29, 2026)

| Bottleneck | Impact | Fix |
|------------|--------|-----|
| Workers 5,6 at ~110/hr vs top 4 at ~200/hr | ~35% gap | Likely task queue contention — monitor |
| Workers 7-10 ramping (56-70/hr) | Ramping | Will normalize in 1-2 hours |
| mavity-msv-0 at 14/hr | Different codebase | Not our architecture |
| Hourly Playwright restart at :55 | 2-3 min dip | Already minimal |

**Pitfall:** When workers reconnect after hourly restart, they retry with stale driver connections. Always kill+restart worker processes after the Playwright driver is killed, not just rely on auto-reconnect. The "resetting for retry" loop runs for 2-5 minutes before fresh driver is picked up.

### 7. 7AM Crash Root Cause (Aug 28, 2026)

**Two simultaneous causes at ~06:43-07:00:**
1. **Playwright driver crash** — Driver PID runs 10+ hours, dies at 06:43:56 → all browser contexts lose connection ("Connection closed while reading from the driver")
2. **scout-health.log cron** — System cron at `0 7 * * *` (ID 228) runs heavy SQL, may contribute

**Fix 1:** Hourly browser restart cron (deployed) — prevents driver crash
**Fix 2:** Move scout-health.log from 7am to 5am or 9am (1-line crontab change)

## Throughput Anomaly Diagnosis (Sep 11, 2026)

**Root constraint: CPU, not scraper count.** k11-alpha has 16 cores (`nproc`=16)
but runs at load 25-55 (1.5-3.5x oversubscribed) — 36 MSV workers + all the
Hermes gateways + other pipelines. When oversubscribed, every scraper and its
Playwright browser is CPU-starved and per-worker throughput collapses. The
30K/day goal is CPU-bound: adding MORE workers adds thrash, not throughput.

**Thrash-relief tell:** throughput goes UP while worker count goes DOWN. That
inversion is CPU-contention relief, not a code fix. Verified 2026-09-11: 8
workers (msv-scraper@1-4 + msv-firefox@1-4) SIGKILL'd at 06:13 → the surviving
28 sped up 453→753/hr (more output from FEWER workers). The 8 returned fresh at
~08:15 → 1,243/hr. A naive read credits the 08:15 restart; the real cause was
the 06:13 cull freeing CPU.

**Diagnosis sequence (~5 min):**
1. Hourly buckets of the metric (`msv_date` by HH24:00) to locate the ramp.
2. Worker etimes (`ps -o etimes=,args=`) — a cluster of near-identical etimes
   = one batch restart event.
3. `journalctl --since <t> | grep -E 'Started|exited|KILL|FAILURE|Scheduled
   restart'` to find SIGKILL (status=9/KILL) and crash/restart events.
4. `/var/log/memory-watchdog.log` (UTC) — swap% + load history vs `nproc`.
5. `nproc` + `uptime` to compare load to core count.

**Classifying a worker kill (avoid misattribution):**
- OOM killer: swap near full AND MemAvailable near 0 (not at swap~10%/avail~59Gi).
- memory-watchdog.sh: only kills oldest Firefox at swap >= 95% (CRITICAL).
- firefox-ttl-cleanup.sh: kills >6h-old browser binaries on :00/:15/:30/:45.
- SIGKILL of a scraper MAIN process with none of the above = manual/agent kill -9.

**Gotchas:**
- `systemctl restart msv-worker@4` firing every 60s on a MASKED unit = no-op
  burning sudo. `systemctl status` shows `masked`; don't assume a restart loop
  does anything.
- `agent.tool_executor` WARNING lines in journal = another Hermes agent is
  investigating the same thing; read its command output before duplicating work.

See `references/throughput-anomaly-diagnosis-2026-09-11.md` for the full transcript.

## References
- `references/hourly-browser-restart.md`
- `references/throughput-anomaly-diagnosis-2026-09-11.md`
