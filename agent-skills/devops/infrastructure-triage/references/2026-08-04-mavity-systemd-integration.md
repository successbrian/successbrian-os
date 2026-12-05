# Mavity + Systemd Integration — Aug 4, 2026

## Context

**Problem:** Mavity watchdog (systemd timer, runs every 3 min) was restarting the altair Hermes gateway, which killed the internal cron scheduler and all running cron jobs. This happened because:
1. `hermes-gateway-altair.service` exists with `Restart=always` (systemd manages altair gateway)
2. Mavity's `check_gateway("altair")` saw the gateway as "not running" during brief restarts
3. Mavity called `restart_gateway("altair")` which conflicted with systemd's own restart logic
4. Result: 102 cron jobs showed "Gateway shutdown (post-interrupt) killed the job's tool subprocess"

## Solution

**Altair gateway is now fully managed by systemd** (`hermes-gateway-altair.service`). Mavity should ONLY watch Lyra gateway.

### Updated Mavity Logic (Aug 4, 2026)

```python
# ── 5. Check critical gateways ───────────────────────────────
# altair gateway is now managed by systemd (hermes-gateway-altair.service)
# with Restart=always — Mavity should NOT manage it to avoid conflicts
for profile in ["lyra"]:
    if not check_gateway(profile):
        issues.append(f"{profile} gateway not running")
        if restart_gateway(profile):
            actions.append(f"Restarted {profile} gateway")
            write_a2a_alert(f"**{profile} gateway was not running.** Restarted by Mavity.")
```

### Systemd Service Configuration

`/etc/systemd/system/hermes-gateway-altair.service`:
- `Restart=always`
- `RestartSec=15`
- `RestartMaxDelaySec=300`
- `RestartSteps=5`
- `RestartForceExitStatus=75`
- `KillMode=process`
- `TimeoutStopSec=210`
- `MemoryMax=2G`
- `OOMScoreAdjust=-100`

This provides robust self-healing without Mavity interference.

## Pattern: Systemd for Gateways, Mavity for Infrastructure Watchdog

| Component | Managed By | Why |
|-----------|------------|-----|
| Altair gateway | systemd (`hermes-gateway-altair.service`) | Restart=always, proper resource limits, journal logging |
| Lyra gateway | Mavity (watchdog) | No systemd service yet; Mavity provides heartbeat-based restart |
| Cron scheduler | `cron_ticker.py` (systemd user service) | Independent of gateway process — survives gateway crashes |
| A2A hub | systemd on Node Zero | Infrastructure service, not agent-specific |

## Key Principle

**When a service has a systemd unit with `Restart=always`, external watchdogs (Mavity, cron scripts, manual restarts) should NOT also manage it.** They create race conditions and kill the service's own restart logic.

**Mavity's role:** Watch infrastructure that doesn't have systemd units yet (Lyra gateway, A2A hub health, cron JSON integrity, disk space). NOT watch systemd-managed services.

## Verification

After this fix:
- Mavity runs every 3 min, writes heartbeat, checks Lyra heartbeat
- Mavity checks cron JSON integrity (altair + lyra)
- Mavity checks A2A hub
- Mavity checks disk space
- Mavity does NOT check altair gateway
- systemd handles altair gateway restarts automatically
- `cron_ticker.py` keeps cron scheduler alive during gateway restarts

## Related

- `references/2026-08-03-telegram-conflict-resolution.md` — root cause of why gateway was crashing (Telegram 409 conflicts)
- `scripts/telegram_restart.sh` — scheduled restart script for gateway (uses timeout=0, safe)
- `scripts/telegram_monitor.sh` — monitoring script (uses timeout=0, safe)