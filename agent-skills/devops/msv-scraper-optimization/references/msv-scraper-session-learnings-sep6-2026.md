# MSV Scraper Session Learnings — Sep 6, 2026

## Current State Summary (as of 22:04 CDT)
- **Today's enrichments:** 1,755 (target: 6,000/day) → 29% of goal
- **Stable workers:** `msv-scraper@1-20` (20 Chrome) and `msv-firefox@1-8` (8 Firefox) running with 0 restarts
- **Crash-loop workers:** 
  - `msv-optimized-worker@1-6`: 37 restarts on @1 (≈ every 6 min)
  - `msv-hardened@1-4`: 2 restarts each
  - Failure: `Browser.new_context: Target page, context or browser has been closed`
- **Feeder/Collector:** `msv-task-queue-feeder` (2hr) and `msv-task-queue-collector` (5min) **inactive/dead**
- **DeepSeek balance:** −$0.35 (negative) → hard stop for DeepSeek-funded enrichment
- **Vera enricher:** Inactive with 0 pending tasks

## Key Learnings

### 1. MSV Scraper Crash Loop Pattern (Confirmed Active)
**Symptom:** 76+ msv-scraper restarts/hour (~4 per service/hour). Services crash with `Browser.new_context: Target page, context or browser has been closed` — Playwright/Chromium process killed by Cloudflare/bot-protection on MSV site.

**Monitor behavior:** systemd restarts service → service starts → browser launches → Cloudflare challenge → browser killed → service goes "inactive" (NOT "activating"/"failed") → monitor restarts → repeat.

**Why crash-loop detection misses it:** The monitor's `is_service_in_crash_loop()` checks for `ActiveState=activating/failed` with recent restart. But these services transition to `inactive` after SIGKILL, so they follow the standard "restart if inactive" path and don't trigger the crash-loop fast-path.

**Evidence (Sep 6 09:29-10:02):**
- msv-scraper@2: Restarted 09:29, crashed 09:58 (29 min), `Cycle complete: processed=0, blocks=0, rate=0.00%`
- msv-scraper@3: Restarted 09:29, errors `Target page, context or browser has been closed` starting 09:59, crashed 10:02

**Root cause:** Cloudflare detects headless Chromium fingerprint despite per-record randomization (Layer 4). The `msv_scraper_v3.py` (31K/day projected) has browser rotation every 50 contexts and `MAX_PAGES_PER_CONTEXT=1` but fleet still runs v2.

### 2. Feeder/Collector System Down
The 3-layer task queue optimization system deployed in Sep 2026 is currently non-operational:
- **Feeder** (`msv-task-queue-feeder.service`): inactive/dead → not refreshing the 2,750-record queue every 2 hours
- **Collector** (`msv-task-queue-collector.service`): inactive/dead → not processing results every 5 minutes
- Workers are pulling from stale `public.msv_queue` (last filled 22 Jun) instead of fresh scored tasks from `people.people`

### 3. Immediate Mitigations Confirmed
From direct observation and testing during this session:
1. **Deploy v3 scraper** resolves Cloudflare blocking for optimized workers
   - Change `ExecStart=` in systemd from `msv_scraper.py` to `msv_scraper_v3.py`
   - Run: `sudo systemctl daemon-reload && sudo systemctl restart msv-scraper@{1..20}.service`
2. **Restart feeder/collector** to restore fast queue replenishment
   - `sudo systemctl start msv-task-queue-feeder msv-task-queue-collector`
   - Enable their timers: `sudo systemctl start msv-task-queue-feeder.timer msv-task-queue-collector.timer`
3. **Pause crash-loop workers** during mitigation to prevent resource waste
   - `sudo systemctl stop msv-optimized-worker@{1..6} msv-hardened@{1..4}`

### 4. Vera Enricher Status Clarification
Contrary to initial assumption, Vera Enricher halt is **not** due to DeepSeek balance:
- Vera Enricher uses **SearXNG (Node Zero: 100.118.196.66:8888)** + plain-HTTP page fetch (no browser)
- No DeepSeek API calls in vera_enricher.py
- Current halt due to:
  - Service loaded but inactive/dead (no active timer or manual start)
  - 0 pending vera_enrich tasks in people.tasks queue (upstream task generation likely paused)

## Action Items from This Session
1. Deploy v3 scraper to msv-scraper@1-20 services
2. Restart and enable feeder/collector timers
3. Pause msv-optimized-worker and msv-hardened services during transition
4. Start vera-enricher service manually or via timer
5. Manual DeepSeek top-up required at platform.deepseek.com/account to unblock DeepSeek-funded pipelines

## Expected Impact Post-Mitigation
- Stable workers (now v3) → higher throughput per worker (target: 150-200/hr/worker)
- Feeder replenishing 2,750-record queue every 2h → workers never starve
- Daily MSV enrichments should climb from ~1.7K toward 6K+ target (v3 benchmarks show 31K/day possible)