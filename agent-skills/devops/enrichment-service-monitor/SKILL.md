---
name: enrichment-service-monitor
description: "Monitors enrichment services and auto-restarts on failure."
version: 1.1.0
tags: [enrichment, monitoring, vera, msv, service-restart]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Enrichment Service Monitor

## Purpose
Automatically monitors enrichment services (vera_enricher, enrichment-monolith, msv workers) and restarts them when they fail or become unresponsive, preventing enrichment pipeline downtime.

## Services Monitored
- vera_enricher.service - Main Vera enrichment worker
- enrichment-monolith.service - 5-minute enrichment cycle coordinator  
- gemini-enrichment.service - Gemini enrichment worker (qwen2.5 task extraction)
- msv-worker@*.service - MSV enrichment workers (1-3)
- verified-msv-scraper@*.service - Verified MSV scrapers
- msv-scraper@*.service - MSV scrapers
- msv-firefox@*.service - MSV Firefox scrapers
- wildcard-worker@*.service - Wildcard workers for BBB enrichment/pricing

## Detection Logic
1. **Service Status**: Uses systemctl is-active to check if services are active
2. **Task Processing**: For vera_enricher only — checks pending vera_enrich tasks in people.tasks to distinguish "by design idle" from "stuck"
3. **Process Health**: Verifies actual processes are running via pgrep
4. LLM failure detection delegated to llm-failure-auto-fixer skill

## Auto-Restart Actions
When a service fails:
1. If already inactive: `sudo systemctl reset-failed` + `sudo systemctl start` (avoids D-Bus timeout on dead services)
2. If active but unhealthy: `sudo timeout 25 systemctl restart` (falls back to stop+reset+start on failure)
3. Verifies service is active after restart
4. Max 3 restart attempts per service before escalating
5. Only escalates to Brian if automated recovery fails

## Known Issues & Fixes (Sep 2026)
|- **Cron timeout when many services are down (Sep 5)**: The monitor's per-service sleep (10s in `restart_service` + 15s settle in `check_and_restart_services` = ~25s per service) means that if 20+ services are simultaneously inactive, the script exceeds the 300s cron timeout before finishing. On Sep 5, all 8 `verified-msv-scraper` + 5 `msv-scraper` were restarted by the monitor in ~280s, but it timed out before reaching the remaining 15 `msv-scraper@6-20` and 4 `msv-firefox@5-8`. **Workaround**: When the monitor times out, run a batch restart of the remaining inactive services (simple `reset-failed + start`, no crash-loop check needed), then re-run the monitor to confirm all-green. **Future fix**: reduce or eliminate the 15s settle sleep in the main loop — services that are simply inactive (not crash-looping) start in <2s; the 10s verification sleep in `restart_service` is sufficient. **Applied Sep 5**: Reduced `restart_service` sleep from 10s to 3s (inactive services start in <2s, 3s gives safe margin). Combined with 2s settle sleep, 28 inactive services now take ~140s (28 * 5s) vs previous 336s — well within 300s cron timeout.
|- **D-Bus timeouts**: `systemctl start/stop/restart` times out when run as non-root user. Fixed by prefixing write operations with `sudo`.
|- **psycopg2 connection hang**: DB queries without connect_timeout caused 59s cycle times. Fixed by adding `connect_timeout=5`.
|- **Incorrect task-based check for msv-firefox/msv-scraper**: Script queried for `msv_scraper` task_type which does not exist in people.tasks. These are long-running daemons (nonstop loop with SLEEP_IDLE=10), NOT on-demand batch jobs. Fixed by removing the task-based check — they now follow the standard "restart if inactive" logic.
|- **msv-firefox@5-8**: Found inactive + disabled (crashed Sep 4, D-Bus timeout prevented restart). Manually restarted + enabled Sep 5. @1-4 were active but also disabled — re-enabled for boot auto-start.
|- **vera_enricher task query timeout (Sep 5)**: The monitor's vera_enricher task query used `task_type IN ('vera_enrich', 'vera')`. The `'vera'` task_type does not exist in people.tasks, and including it in the IN clause prevented PostgreSQL from efficiently using the `idx_tasks_pending_vera` partial index on a 10.2M-row table. Under high system load (51+), the 5s statement timeout was consistently hit, causing the query to return -1 (unknown). This masked a **real pending vera_enrich task** — the monitor treated the timeout as "no pending tasks" and skipped restarting vera_enricher for 24+ hours. Fixed by removing `'vera'` from the `vera_enricher.service` task mapping (now only ["vera_enrich"]), allowing the query to use the partial index and return instantly. After the fix, the monitor immediately detected 1 pending vera_enrich task and restarted vera_enricher, which processed it in 36s.
|- **Missing cron timer/service (Sep 5)**: The enrichment-service-monitor had NO scheduled execution — the systemd timer/service files were completely absent, and no crontab entry existed. **Fixed**: Created `/etc/systemd/system/enrichment-service-monitor.service` (oneshot, runs script with --once) and `/etc/systemd/system/enrichment-service-monitor.timer` (OnCalendar=*:0/5:00, Persistent=true). Timer enabled and started — monitor now runs every 5 minutes automatically. **Note**: verified-msv-scraper@* services DO exist and are active (earlier `systemctl list-unit-files` check was misleading; `systemctl is-active` confirms all 8 are running). Monitor completes in ~4-5 seconds when all services healthy, with zero restarts needed.
|- **CRITICAL: msv-scraper crash-looping (Sep 5, 23:00)**: Observed **76 msv-scraper restarts in 1 hour** — ~4 crashes per service per hour. Root cause: Playwright `Browser.new_context: Target page, context or browser has been closed` errors, likely from Cloudflare/bot-protection on the MSV (MenStoppingViolence.org) website causing the headless Chromium browser to crash. This drives the monitor to need restarts on nearly every cycle, and when multiple scrapers crash simultaneously, the sequential per-service restart cost (~30s each, see next item) causes cron timeout. **Mitigation**: The 5-minute timer interval allows the monitor to catch up over 2-3 cycles. **Action item**: Investigate MSV scraper resilience — possibly add browser recreation retry logic inside the scraper process itself, or increase SLEEP_IDLE to reduce Cloudflare interaction frequency.
|- **Per-service `systemctl start` cost for MSV scrapers (~28s)**: The skill documentation states "services that are simply inactive (not crash-looping) start in <2s" — this is accurate for lightweight services but **not for MSV scrapers**, which require Playwright/Chromium browser initialization. Each `sudo systemctl start msv-scraper@N.service` takes ~28s to return (measured in monitor logs Sep 5 22:55–23:03). With the 3s restart sleep + 2s settle, the per-service cost is ~33s. When 11+ scrapers are down simultaneously, the monitor hits the 300s cron timeout. The multi-cycle auto-recovery (5-min timer) is the current workaround. **Future fix**: Parallelize restarts using background `systemctl start &` for inactive services, or add a `--batch-start` mode that starts all inactive services concurrently then verifies.

## Post-Fix Verification (Sep 6 2026)
|- **Timer active**: `enrichment-service-monitor.timer` running since Sep 6 14:44 CDT, triggering every 5 min. Monitor completes in ~10-15s when all services healthy.
|- **vera_enricher query fixed**: Direct DB query confirms 0 pending `vera_enrich` tasks in 103ms using `idx_vera_enrich_claim_opt` index (no timeout). Monitor correctly leaves vera_enricher inactive by design when queue empty — vera_enricher last ran Sep 6 15:53, processed 5 cycles, exited gracefully with "Queue exhausted".
|- **Sep 5 crash incident stabilized**: 76 msv-scraper restarts in 1 hour (Sep 5 23:00) caught up via 5-min multi-cycle auto-recovery. By Sep 6 17:00, all 20 msv-scraper, 8 msv-firefox, 8 verified-msv-scraper active.
|- **Single failure caught**: Sep 6 17:05 — `verified-msv-scraper@6` detected inactive, restarted in 11s, verified active with 1 process. No further restarts needed in subsequent cycles (17:10, 17:15, 17:20, 17:22 manual run).

## Configuration
- Check interval: Every 5 minutes (cron one-shot mode with `--once`)
- Restart cooldown: 10 minutes between same-service restarts
- Max attempts: 3 per service before requiring manual review
- DB connection timeout: 5 seconds (psycopg2 connect_timeout)
- All systemctl write ops use sudo (passwordless) to avoid D-Bus timeouts

## Integration
- Works with llm-failure-auto-fixer for LLM API failure detection
- Shares patterns with production-alert-remediation skill
- Feeds health metrics to enrichment-pipeline-diagnostics
- Triggers deeper diagnostics if automated restarts fail

The monitoring script is at:
`/home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py`