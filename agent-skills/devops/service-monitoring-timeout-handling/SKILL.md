---
name: service-monitoring-timeout-handling
title: Handling Timeouts in Service Monitoring Scripts
description: Use when monitor timeout. Prevention and batch recovery.
version: 1.0.0
tags: [devops, monitoring, timeout, systemd, batch-restart]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Service Monitoring Timeout Handling

## Purpose
Provides patterns for preventing cron timeouts in service monitoring scripts when many services require simultaneous restart, and recovery procedures when timeouts occur.

## Problem
Service monitoring scripts that check and restart services sequentially can exceed cron timeouts (typically 300s) when:
- Many services are simultaneously inactive (20+ services)
- Each service restart takes significant time (e.g., MSV scrapers with browser initialization: ~28s each)
- The script uses fixed sleep intervals between service checks

## Prevention Patterns

### 1. Reduce Per-Service Overhead
```python
# Instead of fixed 10s+15s = 25s per service:
time.sleep(3)   # Reduced verification sleep (inactive services start in <2s)
time.sleep(2)   # Reduced settle sleep (was 15s)
# Total: ~5s per service instead of ~25s
```

### 2. Early Exit for Healthy Systems
```python
# Check if any action is needed before processing all services
services_needing_attention = [s for s in SERVICES if needs_restart(s)]
if not services_needing_attention:
    logger.info("All services healthy - skipping processing")
    return  # Early exit saves time
```

### 3. Prioritize Critical Services
```bash
# Restart critical services first, non-critical in batch
CRITICAL_SERVICES="vera_enricher.service enrichment-monolith.service"
for service in $CRITICAL_SERVICES; do
    if needs_restart "$service"; then
        restart_service "$service"
    fi
done

# Then handle remaining services in batch
```

## Recovery Pattern for Timeout Events

When a monitoring script times out (exit code 124):

### Step 1: Identify Remaining Work
```bash
# List all inactive services matching your monitoring pattern
inactive_services=$(systemctl list-units --state=inactive --no-pager | \
    grep -E '(vera_enricher|enrichment-monolith|gemini-enrichment|msv-|wildcard-worker)' | \
    awk '{print $1}')
```

### Step 2: Batch Restart Inactive Services
```bash
# Reset failed state and start all inactive services concurrently
for service in $inactive_services; do
    sudo systemctl reset-failed "$service" &
    sudo systemctl start "$service" &
done
wait  # Wait for all background processes to complete
```

### Step 3: Verify Recovery
```bash
# Re-run the monitor to confirm all services are healthy
/path/to/monitor_script --once

# Or manually verify critical services
systemctl is-active vera_enricher.service
systemctl is-active enrichment-monolith.service
```

## Timing Guidelines
- Inactive (non-crash-loop) services: ~2s to start
- Services requiring browser/init (MSV scrapers): ~25-30s to start
- With 2s settle time: ~4s per lightweight service, ~32s per heavyweight service
- Maximum safe concurrent services in 300s cron: ~75 lightweight, ~9 heavyweight

## Integration Tips
- Add timeout detection to monitoring scripts: `if [ $? -eq 124 ]; then`
- Log timeout events for trend analysis
- Consider adaptive sleep times based on service type
- Document the recovery procedure in your runbook

## systemd Restart Timeout vs. Service State

A restart command can time out while systemd is still draining the old process, killing it, and starting the replacement. Do not classify the service as failed solely from the command's exit code or timeout message.

For a systemd service restart:
1. Use a timeout long enough for the service class; for the cron ticker, allow up to 120 seconds.
2. After the command, query `systemctl --user is-active` and inspect `ActiveState`, `SubState`, and `MainPID`.
3. If the command timed out but the service is active, record a warning and treat recovery as successful; compare the MainPID with the pre-restart PID when possible.
4. If the service is inactive or in a failed state, report a real failure and continue with the normal recovery/escalation path.
5. Re-run the service's health check after recovery. For the LLM auto-fixer, also re-run Ollama, KiloCode, Sonic config/env cleanliness, cron-drift, monitor-script, and final-verifier checks.

After changing restart logic, run a focused ad-hoc verification with a temporary `/tmp/hermes-verify-*` script. Cover normal success, timeout-with-active-service recovery, and true failure; remove the temporary script afterward. Describe this as ad-hoc verification, not a full test-suite result.

## Deactivating Hang State

When a service shows `deactivating` in systemd but processes are still running, systemd has issued stop but the processes didn't exit (common with Chromium/Playwright processes that ignore SIGTERM). **The service will NOT recover on its own.**

**Fix:**
```bash
# 1. Kill the stuck processes
sudo pkill -9 -f "msv_scraper_v3.py --id=N"  # or the relevant process pattern
# Also kill the Playwright chrome binary if visible
sudo pkill -9 -f "chrome-linux64/chrome"
sleep 2
# 2. Reset and restart
sudo systemctl reset-failed "svc-name"
sudo systemctl start "svc-name"
```

This commonly occurs during rapid restart sequences when multiple scrapers are stopped/started simultaneously (batch MSV scraper inactivation pattern).

## Concrete Implementations

### enrichment-service-monitor
Full working implementation at `scripts/enrichment_service_monitor.py`. Key parameters validated by the 5-min cron timer:
- Restart sleep: 3s (reduced from 10s on Sep 5 — inactive services start in <2s)
- Settle sleep: 2s (reduced from 15s)
- Per-service cost: ~5s → 28 inactive services = ~140s (well under 300s cron timeout)
- MSV scraper start time: ~25-30s each (Playwright/Chromium init) — still the bottleneck when 11+ are down simultaneously
- Vera-enricher idle-by-design check: queries `people.tasks WHERE task_type='vera_enrich' AND status='pending'` before restarting — skip if queue is drained
- **Verified Sep 16 2026**: 51/51 services active (1 vera_enricher inactive by design, 0 pending tasks), 0 restarts, ~3s runtime across 2 manual runs today (07:57, 23:07 CDT). All MSV scrapers stable since Sep 6 — no crash-loop incidents for 10+ days. Timer auto-fires every 5 min, all cycles complete in 4-6s each.
- **Verified Sep 18 2026**: Monitor ran --once at 01:45 CDT — 0 restarts, ~5s. Timer active, firing every 5 minutes (confirmed via journalctl). All services healthy. MSV scrapers self-recovering since Sep 6 (no crash-loop incidents for 12+ days).
- **Verified Sep 19 2026 (01:31 CDT)**: Monitor ran --once at 01:31 CDT — 11 restarts (vera_enricher + verified-msv-scraper@1-10). All 10 verified-MSV scrapers went inactive simultaneously between 01:20-01:31 CDT (recurring Cloudflare crash-loop batch pattern, first observed Sep 5). Runtime: 61s. All 63 services recovered and confirmed active. **Batch MSV scraper inactivation is the known residual risk** — the 5-minute timer provides automatic multi-cycle recovery, but scraper-level resilience fix (browser recreation retry or SLEEP_IDLE increase) remains open.
- **Verified Sep 19 2026 (13:36 CDT)**: Monitor ran --once at 13:36:04 CDT, completed in ~9s. `verified-msv-scraper@8` detected mid-deactivation with Cloudflare-bypass `Browser.new_context` errors (same root cause as Sep 5 crash-loop). Monitor auto-restarted; service recovered to active (PID 59495) within 30s. All 41/41 services healthy post-cycle. Confirms 5-minute timer multi-cycle auto-recovery remains effective against ongoing MSV Cloudflare crash-loops — no escalation required.
- Detailed session log: `references/monitor-run-sep19-1336-cdt.md`

### Sep 19 Batch Failure Pattern — Key Data
When verified-MSV scrapers go down in a batch (both observed instances: Sep 5 and Sep 19):
- All 10 verified-msv-scraper@N services go inactive within ~10 minutes simultaneously
- Recovery is automatic via the 5-minute enrichment-service-monitor timer
- Sequential restart cost: ~60s for 11 services (3s sleep + 2s settle = ~5s/service)
- Root cause: Playwright `Browser.new_context: Target page, context or browser has been closed` (Cloudflare/bot-protection crash)
- **Open action item**: Investigate scraper-level fix — browser recreation retry logic or increased SLEEP_IDLE to reduce Cloudflare interaction frequency

### Orphan Process Detection
When a service shows `inactive` in systemd but a process IS running (started outside systemd via cron or manual invocation), the monitor will NOT detect it (it checks `systemctl is-active`, not `pgrep`). If you manually restart a service the monitor skipped, kill any non-systemd processes before re-running the monitor to avoid duplicate instances.

**Verification script**: Run `sudo bash scripts/check_services.sh` (support file in this skill's `scripts/` dir) to check all monitored services AND detect orphan processes.

**Batch restart**: When the monitor times out, run `sudo bash scripts/batch-restart.sh` (same `scripts/` dir) for parallel restart of all inactive services — far faster than waiting for 5-min multi-cycle recovery.

## Related Skills
- enrichment-service-monitor: Primary implementation of these patterns; see `references/enrichment-monitor-timeout-patterns.md` for service inventory, design decisions, and the vera-enricher idle-by-design pattern
- production-alert-remediation: Similar service recovery patterns
- infrastructure-triage: Broader infrastructure recovery techniques
- llm-failure-auto-fixer: LLM fallback and cron-ticker recovery workflow
