# Vera Enricher Idle-Restart Cycle — Sep 19, 2026

## Context

Session: Enrichment Service Monitor run at 14:23-14:25 CDT, Sep 19 2026.

## Observations

### 14:23:39 CDT — Monitor (--once): all healthy
- 0 restarts, ~7s. All 65 services active. No intervention needed.

### 14:24:14 CDT — Vera_enricher found inactive
- Manual detection (between timer cycles): `systemctl is-active` → inactive
- Manual restart: `sudo systemctl reset-failed vera_enricher.service && sudo systemctl start vera_enricher.service`
- Result: Active, 3 processes, started at 14:24:14

### 14:25:01 CDT — Timer cycle: all healthy
- Timer fired: 0 restarts, ~8s. All 65 services confirmed active.

### Crash Frequency (14:15-14:25)
- **14:15** — dead → restarted by monitor
- **14:20** — dead again → restarted by monitor
- **14:23** — alive (manual run caught it healthy)
- **14:24** — dead again → manually restarted
- **Pattern**: 3 crashes in ~10 minutes, then stabilization after manual restart at 14:24

### Process Signatures (from systemctl status)
- PID 3079 (Sep 19 14:24): `/home/successbrian/.hermes/hermes-agent/venv/bin/python -u /home/people_enricher/scrapers/vera/vera_enricher.py --seed-limit 50 --batch 5 --max-queries 10 --sleep 60`
- Previous (Sep 18 23:39): PID 38350 had `--seed-limit 50 --batch 5 --max-queries 10 --sleep 60` and PID 39902 had `--seed-limit 50 --batch 5 --max-queries 4 --sleep 300`
- **Multiple concurrent configurations**: at least 2 different `--max-queries` / `--sleep` profiles running simultaneously

## Root Cause Assessment

Same pattern as Sep 18: vera_enricher processes its queue, exits gracefully ("Queue exhausted"), then sits inactive until the monitor restarts it on the next 5-min cycle. **Not crash-looping** — it exits cleanly and restarts reliably.

**Systemic gap**: The systemd unit (`/etc/systemd/system/vera_enricher.service`) lacks `Restart=always` or `Restart=on-failure`. Combined with the service's graceful-exit behavior, this forces the monitor to manually intervene every cycle. Adding `Restart=always` (or `Restart=on-failure` with a short `StartLimitIntervalSec`/`StartLimitBurst` to allow periodic restarts) would let systemd handle idle restarts natively, reducing monitor burden from ~5-min manual cycles to zero-touch.

## Escalation Criteria (unchanged)
- 3× consecutive failed restarts → escalate to Brian
- 0 processes after restart → escalate
- No task processing after restart within reasonable window → escalate

## Cross-Reference
- `references/vera-idle-restart-cycle-2026-09-18.md` — Sep 18 evidence (same pattern, 5-min cycling)
- `enrichment-service-monitor` skill — monitors and auto-restarts this service
- Second brain entry: "Enrichment Service Monitor cycle 2026-09-19 14:24" (verified, tags: enrichment, monitor, vera_enricher, cycle)
