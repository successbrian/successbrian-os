---
name: service-health-monitor
description: Detect and auto-restart dead systemd services.
version: 1.0.0
tags: [devops, monitoring, systemd, service-recovery, automation]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# Service Health Monitor

## Purpose
Automatically monitors systemd services and restarts them when they fail, preventing pipeline downtime across large service fleets.

## Detection Logic
1. **Service Status** — use `systemctl is-active <service>` to check if each service is active
2. **Process Health** — verify processes via `pgrep`
3. **Queue State** — for task-driven workers, check pending tasks to distinguish "idle" from "stuck"
4. **Crash Loop** — detect activating/failed state with recent restarts

## Crash-Loop Diagnosis & Root Causes (Sep 2026)

A unit stuck in `activating (auto-restart)` with a climbing restart count is
silently degrading the box — it re-runs every RestartSec, sometimes for days.

**Fast detectors:**
- `systemctl list-units --no-pager | grep -Ei 'activating|deactivating|failed'`
  → "activating auto-restart" = restart loop.
- `systemctl show <svc> -p NRestarts` → the definitive counter. 50k+ restarts
  means days of crash-looping; a stable NRestarts over ~15s means you've fixed it.
- `systemctl list-timers --all` → a timer with `NEXT` = "n/a" and a stale LAST
  fired once and won't re-fire (daemon runs, nothing re-arms it).

**Two recurring root causes (both fixed Sep 30, 2026):**
1. **Orphan process holds the port.** A detached process (started outside
   systemd, PPID 1) binds the unit's port; the systemd unit crash-loops with
   `OSError: [Errno 98] Address already in use`. Fix: find it (`ss -tlnp` or
   `fuser -v <port>/tcp`), kill the orphan, and let the `Restart=always` unit
   auto-recover — you often do NOT need `systemctl restart` (which may require
   sudo you don't have).
2. **ExecStart points at the hermes venv python, which has NO psycopg2.** Any
   service whose ExecStart is
   `/home/successbrian/.hermes/hermes-agent/venv/bin/python` and that does
   `import psycopg2` will crash-loop with
   `ModuleNotFoundError: No module named 'psycopg2'`. Fix: point ExecStart at
   `/usr/bin/python3` (system python3 has psycopg2 2.9.12). The hermes venv is
   psycopg2-free by design.

**Recovery without sudo:** with `Restart=always`, clear the blocker (kill orphan
/ fix ExecStart) and the next auto-restart (RestartSec later) picks up the change
— observed to take effect even when a manual `daemon-reload` fails on sudo auth.
A clean `sudo systemctl daemon-reload && systemctl restart <svc>` is still
preferred when sudo is available.

## Auto-Restart Pattern
When a service fails:
1. If already inactive: `sudo systemctl reset-failed <service>` + `sudo systemctl start <service>`
2. If active but unhealthy: `sudo timeout 25 systemctl restart <service>`, falling back to stop+reset+start
3. Verify service is active after restart
4. Max 3 restart attempts per service before escalating

## Key Timing
- Check interval: every 5 minutes via systemd timer (Persistent=true)
- Restart cooldown: 10 minutes between same-service restarts
- Keep settle time minimal (2-3s) to avoid cron timeouts when many services are down
- For slow-starting services (Playwright/Chromium ~28s), rely on multi-cycle recovery

## Verification After Restart
- Confirm `systemctl is-active` returns `active`
- Confirm process count > 0 via `pgrep`
- For task-driven workers, verify pending queue is empty or draining

## References
- See `references/enrichment-service-monitor.md` for the enrichment service monitor configuration and session-specific details.