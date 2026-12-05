# Vera Restart Interval Gap — Sep 18 2026

## Problem

`restart_vera_worker()` sends `kill -HUP` to `vera_enricher.py` processes. However, if the process was restarted very recently (within ~5 minutes), it may still be in startup/scanning phase. Sending another HUP or restart disrupts recovery.

## Session context (Sep 18 ~17:21 CDT)

- Alert `vera_enricher.vera_throughput` = 0.0/100 (critical, triggered 16:53 CDT)
- Vera process PID 56446 was already running (started 17:21, just 1 min old)
- Agent sent `kill -HUP` → process died (HUP was fatal, not graceful)
- Agent had to manually restart: PID 59998 with original flags

## Lesson

After sending `kill -HUP` via `restart_vera_worker()`, verify process liveness within 10 seconds. If the process died, restart it immediately with original flags rather than waiting for cron/monitoring.

If a `vera_enricher.py` process was started within the last ~5 minutes, do NOT send another restart — wait and verify throughput before re-attempting.

## Rule

Before calling `restart_vera_worker()`:
1. Find PID: `pgrep -f vera_enricher.py`
2. Check age: `ps -p PID -o etime=`
3. If elapsed < 5 minutes → wait, do not restart
4. Send HUP
5. Wait 5 seconds → check if alive: `ps -p PID`
6. If dead → **use `systemctl restart vera_enricher.service`** (NOT manual background start). The systemd unit is enabled and auto-starts on boot. Verified working Sep 19 16:04 CDT: service went from inactive/dead to active/running in 3 seconds.
7. Verify: `systemctl is-active vera_enricher.service` → should be "active"

## Why systemctl restart, not manual start

Manual background start (e.g., `nohup python3 vera_enricher.py ... &`) works but is fragile — no boot persistence, no process supervision, harder to track. The systemd unit (`vera_enricher.service`) is enabled, runs with proper logging, and restarts cleanly. ALWAYS prefer `systemctl restart vera_enricher.service` when HUP kills the process.

## HUP is Fatal (confirmed Sep 18 AND Sep 19)

`kill -HUP` on `vera_enricher.py` consistently KILLS the process (not graceful). Both Sep 18 (PID 56446) and Sep 19 (PIDs 20777, 29219) sessions confirmed: HUP → process dies. If you HUP and the process dies, skip directly to `systemctl restart`.
