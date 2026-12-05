# Sep 1 2026 Oliabo-Lead Gateway Crash Loop

## Symptoms
- Systemd restart counter: 4,200+
- Log: "Gateway already running (PID 45508)" repeated every ~10 seconds
- Cron jobs not firing despite gateway showing "active (running)"
- Pre-run diagnostic reported "no active alerts" while `production_alerts` contained 6+ unresolved rows

## Root Cause
Stale `gateway run --replace` processes from previous sessions/wrapper scripts were not being cleaned up. These orphaned processes held locks on `~/.hermes-oliabo-lead/state.db`, preventing new systemd-managed instances from starting.

The stale processes had mismatched HERMES_HOME paths:
- Canonical: `~/.hermes/profiles/oliabo-lead/`
- Stale: `~/.hermes-oliabo-lead/`

## Recovery Steps Executed
1. Identified canonical systemd PID via `systemctl --user status hermes-gateway-oliabo-lead`
2. Found stale PIDs holding old state.db: `ls -la /proc/*/fd | grep oliabo-lead/state.db`
3. Killed stale PIDs: `kill -9 50917 31446 36712 45508`
4. Verified PIDs gone: `ps -p <pid>`
5. Systemd auto-restarted cleanly. New Main PID: 54980
6. Waited 60-90 seconds for startup + cron job initialization
7. Verified: `hermes cron list --profile oliabo-lead` showed jobs firing with "ok" status

## Verification
```bash
# Gateway healthy?
systemctl --user status hermes-gateway-oliabo-lead

# Only one gateway process?
pgrep -af 'oliabo-lead'

# Cron jobs firing?
hermes cron list --profile oliabo-lead
```

## Related Alerts
- `leads_produced_hour` = 0.0 — scraper dead since Aug 30 08:08, gateway crash loop fixed but scraper still needs investigation
- `leads_with_email_hour` = 0.0 — tied to lead production halt
- `msv_lookup_throughput` = 395 — fleet restarted at 12:48, partial recovery but still degraded (~15% of target)
