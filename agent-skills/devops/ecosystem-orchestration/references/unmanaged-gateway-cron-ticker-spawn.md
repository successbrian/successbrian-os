# Reference: Gateway Spawned Outside Systemd — cron_ticker.py Pattern

**Date:** 2026-08-30  
**Case:** `arbitrage-scout` profile gateway running without systemd management

## The Problem

A `hermes-gateway` process for profile `arbitrage-scout` (PID 44317) was running outside systemd control:
- Started by `cron_ticker.py` (parent PID 38215) — not by a systemd service
- No corresponding `hermes-gateway-arbitrage-scout.service` at system or user level
- `cron_ticker.py` spawns gateway processes for profiles with cron jobs, but does NOT create systemd units

## Why the Scanner Flagged It

The huddle scan's `scan_for_upgrade_potentials()` checks:
1. Collect all `hermes-gateway` PIDs from systemd (both `--system` and `--user` layers)
2. Scan running processes for `hermes-gateway` processes
3. Any PID not in the systemd set = unmanaged/orphaned

This correctly caught PID 44317 — it was never registered with systemd.

## Health Impact

| Factor | Assessment |
|--------|-------------|
| Process health | ✅ Sleeping, not spinning |
| Memory | ~150 MB RSS — acceptable |
| Restart on crash | ❌ No systemd = manual restart or cron_ticker logic needed |
| Logging | ❌ Not captured by journalctl for this PID |
| Observability | ❌ No service status, no auto-restart |

## The cron_ticker.py Spawn Pattern

```
cron_ticker.py (PID 38215)
  └── hermes --profile arbitrage-scout gateway run (PID 44317)
```

`cron_ticker.py` is a standalone ticker at `~/.hermes/profiles/altair/scripts/cron_ticker.py` that runs independently of the gateway process. It checks and runs due cron jobs every 60 seconds. For some profiles, it may spawn gateway processes directly rather than routing through systemd.

## Verification Commands

```bash
# Check if arbitrage-scout gateway is running
ps aux | grep 'arbitrage-scout.*gateway run' | grep -v grep

# Confirm no systemd service
systemctl list-units --type=service --all | grep arbitrage-scout
systemctl --user list-units --type=service --all | grep arbitrage-scout

# Check parent process
ps -o pid,ppid,cmd -p <PID>

# Check cron ticker spawn logic
grep -n 'gateway' ~/.hermes/profiles/altair/scripts/cron_ticker.py | head -20
```

## Options

1. **Create a systemd service** for `arbitrage-scout` and deprecate the cron_ticker spawn path
2. **Accept as-is** if arbitrage-scout is intentionally ephemeral
3. **Investigate cron_ticker.py** to understand when/why it spawns gateway processes vs. routing through systemd

## Related Context

From SOUL.md (Aug 28): `arbitrage-scout` gateway was noted as running with cron jobs (8am/12pm/4pm) that **haven't fired since July 11**. The current PID 44317 instance started Aug 29 — likely a restart after the previous instance died.

The `arbitrage-scout` profile uses `cron_ticker.py` for lifecycle management, which is a gap: no auto-restart on crash, no journal logs, no health monitoring via systemctl.
