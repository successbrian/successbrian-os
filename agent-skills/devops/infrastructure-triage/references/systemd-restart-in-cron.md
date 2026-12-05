# Systemd Service Restart in Cron/Headless Context

## Problem
`systemctl restart <service>` fails in cron with:
Failed to restart <service>.service: Interactive authentication required.
This happens because cron has no DBus session for systemd's interactive auth.

## Fix
Use `sudo systemctl restart <service>` instead. When running as a user with sudo privileges (e.g. successbrian is in the sudo group), sudo provides non-interactive auth.

```bash
sudo systemctl restart meghan-processor.service
sudo systemctl status meghan-processor.service
```

## Context
- Verified working Sep 17 2026, 05:34 CDT
- User must have sudo privileges and passwordless sudo or cached credentials
- Works for restart, start, stop, and reset-failed

## Verification
sudo systemctl is-active <service>  # should return "active"

## Related
- See service-monitoring-timeout-handling skill for orphan process detection (service shows inactive in systemd but process IS running)
