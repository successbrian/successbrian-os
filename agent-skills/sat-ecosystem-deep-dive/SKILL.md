---
name: sat-ecosystem-deep-dive
description: Saturday ecosystem deep-dive methodology.
version: 1.0.0
tags: [deep-dive, ecosystem, health-check, saturday, infrastructure]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Saturday Ecosystem Deep Dive

Every Saturday 7am CDT, run a proactive 10-category ecosystem health check. Walk all 10 categories even if nothing looks broken. Assign fragility scores 1-5 (5=single point of failure). Deliver to Brian via Telegram + structured writes.

## 10-Check Checklist

### 1. Gateway Health (ALL Profiles)
- List ALL profiles in ~/.hermes/profiles/
- For each: `systemctl --user status hermes-gateway-<profile>`
- Cross-reference with cron jobs that depend on each gateway
- **PITFALL (Sep 19 2026):** All 14 user-level gateway services reported FAILED+DISABLED in systemd since Sep 11, yet 9 orphan gateway processes were running via `hermes_cli.main gateway run --replace` (PIDs 21624, 20492, 7752, 7182, 7162, 7150, 5517, 4747, 4745). **systemd status is WRONG for gateways.** Always cross-check with `ps aux | grep "hermes.*gateway run"`. See `references/gateway-systemd-false-negative.md`.
- Flag profiles that SHOULD have a gateway but don't (scouts, lead agents, enrichment)
- Critical: cross-reference with cron jobs expecting these gateways

### 2. Lyra Watchdog Coverage
- Check if `/home/successbrian/.hermes/profiles/altair/scripts/lyra_watchdog.py` exists (**MISSING as of Sep 19 2026**)
- Compare Lyra's SERVICES list against `systemctl --user list-units | grep hermes-gateway`
- Report Hermes gateway services NOT in Lyra's watchdog list
- Report services IN Lyra's list that don't exist
- **PITFALL:** `lyra_pipeline_monitor.py` can be IDLE — check CPU/RSS: if CPU < 1% and RSS < 30MB after 1 hour, it's stuck (confirmed Aug 8 + Sep 19). Check via `ps -p <PID> -o pid,etime,%cpu,%mem,stat`.

### 3. Scout Pipeline Health (Oliabo)
- Query `public.oliabo_leads` per city: last_created_at per city
- Flag any city with no new leads in >6 hours
- Check scout-health-check cron status and last run
- Verify all Oliabo profiles have gateway services installed and running

### 4. Cron Scheduler Health
- Read `~/.hermes/profiles/altair/cron/jobs.json`
- Find enabled jobs where `next_run_at` > 4 hours ago (stuck scheduler)
- **PITFALL (Sep 19 2026):** All 330 altair cron jobs showed `last_run=""` and `next_run=""`. Timestamps may NEVER be written. Cannot verify firing from timestamps alone. 34 jobs are DISABLED including `scout-health-check` and `lyra-auto-restart`.
- Check critical jobs (oliabo-night-shift, scout-health, lyra-dream, meghan-dream) for missed runs via alternate methods (outbox activity, process logs)

### 5. Database Pipeline Freshness
- `ecosystem_central.pipeline.searxng_results`: max(created_at) per query, flag stale >4h (**column is `scraped_at` not `created_at`**)
- `ecosystem_central.pipeline.searxng_query_queue`: pending count, oldest pending
- `leads_db.people_pool`: last enrichment run timestamp
- `leads_db.leads_raw`: ingestion rate last 24h vs 7-day avg

### 6. Enrichment Pipeline
- `vera_enricher` service: active? processing queue? Throughput = 0 is CRITICAL
- `people-enricher@1-4`: all active? check logs for errors
- enrichment_queue table: pending count, oldest pending, failed count last 24h
- **PITFALL:** Vera showed throughput=0 CRITICAL for 7+ days while people_enricher ran at 298/hr — enrichment bottleneck at single component

### 7. Redis/A2A Messaging
- Check Redis connection, queue depths (successbrian queue, agent inboxes)
- Verify A2A hub process running
- **PITFALL (Sep 19 2026):** `successbrian-svc` (Redis→Telegram bridge) was **DEAD/inactive**. Brian received NO Telegram from Redis queue. Check separately from A2A hub health.
- Check message delivery latency (sent vs delivered timestamps)

### 8. Resource Health
- Disk: `df -h` — flag >85%
- RAM: `free -h` — flag >90%
- GPU: `nvidia-smi` — VRAM usage, processes (NOT FOUND on machines without NVIDIA GPUs — expected for CPU-only nodes)
- CPU load: `uptime` — note 1/5/15 min averages

### 9. External Dependencies
- Kilo Gateway: test API call to free models
- Sonic: health endpoint check (`curl -s http://127.0.0.1:11439/health`)
- SearXNG instance: health endpoint
- Telegram bot: test send (get token from `grep TELEGRAM_BOT_TOKEN ~/.hermes/profiles/altair/.env`; pass via -d not -F in cron)

### 10. Fragility Scoring
For each system, assign 1-5:
- 5 = Single point of failure, no monitoring, no auto-recovery
- 4 = Monitored but no auto-recovery
- 3 = Auto-recovery but gaps in coverage
- 2 = Good coverage, minor gaps
- 1 = Fully resilient, self-healing

## Output Format
**Telegram to Brian** with:
1. EXECUTIVE SUMMARY — 3 bullets: what's broken, what's fragile, what's solid
2. DETAILED FINDINGS — per category, only items needing attention
3. TOP 3 RISKS THIS WEEK — specific, actionable, with owner
4. WHAT'S WORKING WELL — acknowledge healthy parts
5. NEXT WEEK'S FOCUS — 1-2 proactive improvements

## Mandatory Write-Back
- `public.second_brain` — topic: "Sat Deep Dive {YYYYMMDD}", category: infrastructure, confidence >= 0.95
- `public.agent_dreams` — agent=altair, category=daily, title="Saturday Deep Dive {YYYYMMDD}"
- `public.knowledge_bridge` — target='all', urgency='critical' if issues found, else 'routine'
- Full report: `/home/successbrian/reports/saturday_deep_dive_{YYYYMMDD}.md`

## Known Pitfalls (Confirmed)
1. **Gateway systemd false negatives** — systemd reports FAILED while processes run via --replace. Always ps aux cross-check. See `references/gateway-systemd-false-negative.md`
2. **Empty cron timestamps** — jobs.json last_run="" doesn't mean jobs haven't run; may mean scheduler never writes timestamps
3. **execute_code blocks subprocess in cron mode** — must use `terminal` tool for shell commands. Batch via parallel terminal calls, not single execute_code with subprocess
4. **Unicode/emoji in curl Telegram from cron** — triggers security scanner. Use ASCII text only in cron-mode curl commands
5. **successbrian-svc death silent** — Telegram delivery fails without error; verify service status separately
6. **Column name drift** — `searxng_results.scraped_at` not `created_at`; knowledge_bridge columns vary by DB
7. **Cross-DB query trap** — ecosystem_central tables cannot be queried from altair psql session. Connect directly: `psql -h 127.0.0.1 -U successbrian -d ecosystem_central`
