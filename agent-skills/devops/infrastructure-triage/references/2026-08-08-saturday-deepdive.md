# Saturday Deep-Dive Ecosystem Health Check — August 8, 2026

**Run by:** Altair (cron: Saturday Deep-Dive Ecosystem Health)
**Machine:** K11 Alpha
**Time:** 8:00 AM CDT

---

## 🔴 CRITICAL — 4 items

### C1: Cron Ticker Failing — "Tick error: 'expr'" (All 191 Jobs Blocked)
- **Service:** `hermes-cron-ticker.service` (PID 13776, running since Aug 01)
- **Symptom:** 20 "Tick error: 'expr'" in one second at 07:03 today. Journal shows repeated failures.
- **Root cause:** `fallback_providers: []` (EMPTY) in `~/.hermes/config.yaml`. When DeepSeek returns 402 (Insufficient Balance), the cron ticker has zero recovery path. Every LLM call fails → every cron job that needs an LLM fails.
- **Impact:** 191 enabled cron jobs are NOT executing their agent-based work. This has likely been ongoing since Aug 01 (6 days). The ticker itself runs but every job's LLM call fails.
- **Swap impact:** Ticker using 31.2MB swap — memory pressure from repeated failures.
- **Fix:** Add `fallback_providers: ["kilocode", "ollama"]` to config.yaml, then externally restart the gateway (can't restart from inside a gateway process). Same fix needed for all Oliabo profiles.

### C2: 70 Cron Jobs Have model=None provider=None — Will Never Run
- Even if the ticker worked perfectly, these 70 jobs can NEVER execute because the Hermes scheduler requires model+provider set.
- **Affected scouts:** ai-scout, crypto-scout, forex-scout, general-scout, blog-lead-scout, business-credit-scout, health-scout, options-scout, blood-sugar-scout, and ~60 more.
- **These are lead-generation jobs.** The entire scouting fleet is grounded on two separate failure modes (ticker + missing config).

### C3: Swap Usage at 46GB / 201GB — Memory Pressure
- **90GB RAM:** 22GB used, 1.4GB free, 67GB available (mostly buffer/cache)
- **Swap:** 46GB used of 201GB total (23% utilization)
- **Top consumers:** Ollama (6.4GB RES for one model + 255MB for another), OpenClaw gateway (874MB RES), 4 Firefox Playwright instances (~400MB each), Hermes gateways (~270-310MB each)
- **Risk:** If Ollama loads another model, swap pressure could spike. The 780M iGPU shares system RAM — VRAM contention with Ollama models is real.

### C4: Lyra Watchdog — Missing in Action
- `lyra_watchdog.py` NOT FOUND at expected path (`~/.hermes/profiles/altair/scripts/lyra_watchdog.py`)
- `lyra_pipeline_monitor.py` exists at `/home/unified_people_pipeline/pipeline/lyra_pipeline_monitor.py` but NO process running
- **No Lyra process detected via pgrep**
- **Impact:** Zero infrastructure monitoring. No auto-restart of failed services. No DeepSeek diagnosis. No pipeline throughput monitoring. The ecosystem is flying blind.

---

## ⚠️ WARNING — 5 items

### W1: Massive Oliabo City Stalls — Only Edina + Chicago Producing
**Total leads: 74,707 across all cities**

| Status | Cities | Examples |
|--------|--------|----------|
| 🔥 HOT | Edina (13,082 total, 2,956/24h) | Only Edina is scaling |
| ✅ ACTIVE | Chicago (1,451 total, 56/24h) | Modest but steady |
| 🟡 TRICKLE | Duluth (229, 0/24h), Minneapolis (99, 7/24h) | Dribs and drabs |
| 🔴 STALLED | 20+ major cities | Nashville (4,897, 0/24h, 94h), Atlanta (1,706, 0/24h, 93h), Fresno (479, 0/24h, 308h), Murfreesboro (554, 211h), Franklin (501, 211h), Brentwood (406, 93h) |

**Pattern:** Nashville-area cities (Nashville, Murfreesboro, Franklin, Brentwood, Hendersonville, Mount Juliet, Lebanon, Gallatin, Spring Hill, Hermitage, Clarksville, Goodlettsville) — ALL stalled for 93-211+ hours. This suggests the Nashville gateway (oliabo-nashville) is running but not producing NEW leads. The Atlanta gateway shows the same pattern (Roswell 248h, Marietta 193h, Dunwoody 211h, Snellville 248h, Sandy Springs 93h, Johns Creek 250h). The Fresno/Visalia/Clovis/Madera/Hanford cluster is 308h stalled — possibly from the Fresno pipeline saturation noted in earlier cycles.

### W2: Marketplace Listings — 85% Dead/Dropped, Low Velocity
- **34,227 total listings:** 14,845 dropped (43%), 14,366 dead (42%), 3,663 active (11%)
- **Velocity:** 1,313 new in 24h, 2,776 in 7 days — ~400/day
- **eBay API:** Last successful call 06:02 today (213 eBay listings). eBay typo sniper working (689 listings, last at 06:17). But overall velocity is low.
- **Deal pipeline:** 7,014 DISCOVERED, nothing beyond. No GRADED, no ACQUIRED, no SOLD, no SETTLED. The pipeline is not moving deals forward.
- **DealsDesk services:** Only `hermes-gateway-dealsdesk.service` running. `dealsdesk-agent.service` and `dealsdesk-pipeline.service` are NOT running.

### W3: SearXNG Queue — Historical Data, No Active Processing
- **searxng_processor_p3:** 39,378 done (last: Jul 4)
- **meghan-alpha:** 23,692 done (last: Aug 8), 1,803 failed
- **oliabo-lead:** 2,914 done (last: Aug 7)
- **oliabo-edina:** Only 325 done (last: Jul 20)
- **No running/pending queries visible** — the queue is all historical
- **Key concern:** SearXNG query pipeline may not be actively feeding new leads to the scout gateways. This could explain the city stalls.

### W4: 70 model-less Cron Jobs Across 42 Profiles
- 42 Hermes profiles, most with cron jobs
- 210 total jobs in altair profile alone (191 enabled)
- 70 jobs with `model=None, provider=None` — dead on arrival
- **Risk:** Even after fixing the cron ticker, these 70 jobs remain broken
- Need to audit: are these no_agent scripts that don't need a model, or agent jobs that do?

### W5: DealsDesk Velocity Pipeline — Stalled
- 7,014 deals in DISCOVERED status only — nothing graded, acquired, or sold
- DealsDesk agent and pipeline services NOT running as systemd services
- The `hermes-gateway-dealsdesk.service` IS running (gateway process, PID 47346), but the actual scanning agent (`dealsdesk-agent.service`) is missing
- `successbrian-svc` (Telegram bridge) IS running (PID 57731, since Aug 05) — so Redis→Telegram delivery works

---

## ✅ HEALTHY — 6 items

### H1: All 10 Hermes Gateways Active
- oliabo-duluth ✅ | oliabo-edina ✅ | oliabo-mankato ✅ | oliabo-rochester ✅
- oliabo-worthington ✅ | oliabo-chicago ✅ | oliabo-nashville ✅ | oliabo-atlanta ✅
- oliabo-lead ✅ | dealsdesk ✅
- **Note:** No altair gateway systemd service — Altair runs as the current cron session

### H2: A2A Hub Healthy
- Status: OK, version 3.0.0, uptime 50,195s (~14 hours)
- Server: k11-alpha-a2a

### H3: AnythingLLM Online
- API ping: `{"online":true}`, PID 17421

### H4: PostgreSQL Healthy
- ecosystem_central: 1,560 MB | leads_db: 761 MB
- Largest tables: searxng_results (712MB), people_discovery (407MB), marketplace_listings (87MB)
- Outbox active: 11MB, logs: 6MB

### H5: Core Infrastructure Running
- Redis: Running (PID 29948, since Jul 15, port 6379) — but redis-cli inaccessible (possible auth required)
- successbrian-svc: Running (2 days) — Telegram delivery bridge operational
- Ollama: 2 models loaded (llama-server processes), actively serving

### H6: Disk Under Control
- Root: 1.8T total, 1.3T used (75%), 437GB free
- /var/log: 13GB, Hermes dir: 46GB, DealsDesk: 7.3GB
- No immediate disk pressure (<85% threshold)
- No cron jobs >4h overdue

---

## 📈 GROWTH METRICS

| Metric | Last 24h | Last 7 Days | Total |
|--------|----------|-------------|-------|
| Oliabo leads | ~3,000 (mostly Edina) | ~12,000 | 74,707 |
| Marketplace listings | 1,313 | 2,776 | 34,227 |
| System operations log | - | - | growing (77MB) |
| Outbox messages | - | - | 11MB |

---

## 🔮 FORWARD-LOOKING RISKS (Next 7 Days)

1. **Cron ticker cascade failure** — If the fallback_providers empty-chain is not fixed within 24h, the 191 cron jobs remain frozen. This means no overnight scouts, no Saturday prep, no Monday bus report. Impact: NOW.

2. **Oliabo city stall becomes permanent** — Nashville (4,897 leads, 94h stalled) and Atlanta (1,706, 93h) have been silent for ~4 days. If the SearXNG pipeline isn't feeding the gateways, these cities may not recover without manual intervention. Impact: 3-5 days.

3. **Swap exhaustion on model load** — At 46GB swap used, if Ollama loads another large model (e.g., Morpheus at 14B Q6), the additional ~8-10GB could push swap over 50GB and trigger OOM. Impact: random, unpredictable.

4. **DealsDesk pipeline never moves** — 7,014 DISCOVERED deals with no grading, no acquisition, no settlement. The financial feedback loop (flip→reinvest→upgrade) is frozen. Impact: ongoing since the pipeline stopped.

5. **Lyra absence means no auto-healing** — Any service crash (Oliabo gateway, DealsDesk, Ollama) goes undetected until the next manual check. With 10+ gateways and 191 cron jobs, the probability of a silent failure is high. Impact: any time.