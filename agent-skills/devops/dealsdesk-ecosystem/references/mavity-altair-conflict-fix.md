# Mavity/Altair Gateway Conflict Fix — Reference

**Fixed:** August 4, 2026
**Problem:** Mavity watchdog (systemd timer every 3 min) was restarting altair gateway, killing all running cron jobs (102 jobs showed "Gateway shutdown" errors)

## Root Cause

- `hermes-gateway-altair.service` (systemd) manages altair gateway with `Restart=always`
- `/usr/local/bin/mavity` (systemd timer) ALSO checked and restarted altair gateway
- Two watchdogs fighting → gateway restart every 3 minutes → all cron jobs killed mid-run

## Fix Applied

**Updated `/usr/local/bin/mavity`** — Removed altair from Mavity's gateway watch list:

```python
# OLD (line ~180):
for profile in ["altair", "lyra"]:
    if not check_gateway(profile):
        # restart logic...

# NEW:
# altair gateway is now managed by systemd (hermes-gateway-altair.service)
# with Restart=always — Mavity should NOT manage it to avoid conflicts
for profile in ["lyra"]:
    if not check_gateway(profile):
        # restart logic...
```

## Result

- Altair gateway: managed solely by systemd (`hermes-gateway-altair.service`)
- Mavity: watches ONLY Lyra gateway (no systemd service for Lyra yet)
- No more gateway shutdown errors from Mavity interference
- Cron jobs run to completion

## Verification

```bash
# Check altair gateway status (systemd-managed)
systemctl status hermes-gateway-altair.service

# Mavity timer still runs every 3 min
systemctl status mavity.timer

# No more "Gateway shutdown (final-cleanup)" errors in cron job logs
```