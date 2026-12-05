# Deterministic restart failures — retry will NOT help

Discovered 2026-09-16 tracing a recurring `[WARN] Failed to restart pgbouncer / n8n /
sbos-autonomous-monitor` alert storm (every ~15 min, all night). The culprit was Lyra's
`lyra_15min_health.py` → `health_check.py` → `systemd_control()`. Three distinct failure
modes stacked — none transient, so retry/backoff is the wrong fix.

## Triage order (when a watchdog keeps failing to restart a service)

1. **Is the service a real unit on THIS node?**
   `systemctl cat <svc>` → "No files found" means the unit doesn't exist here. A watchdog's
   hardcoded list chases names that belong elsewhere. Example: `health_check.py` line 31
   hardcodes `["sbos-autonomous-monitor", "sbos-autonomous-executor", "pg-outbox-bridge",
   "n8n", "pgbouncer"]` — but `sbos-autonomous-monitor` is not a unit (the real one is
   `sbos-autonomous-executor`, also in the list), and `n8n` lives on Node Zero, not K11-ALPHA.
   `systemctl is-active` on a nonexistent unit returns `inactive`/`failed`, so the monitor
   flags + retries it forever. **Fix the monitor's list, not the service.**

2. **Does the restart run with sudo?**
   `systemctl restart <svc>` without sudo → polkit returns `Interactive authentication
   required`. Confirm passwordless sudo exists with `sudo -n true` (prints
   `HAVE_PASSWORDLESS_SUDO`). `systemd_control.py` runs plain `systemctl {action} {unit}`
   with no sudo, so every system-service restart fails even on a box that HAS passwordless
   sudo. **Fix: sudo, or a sudoers NOPASSWD entry.**

3. **Is the port/socket held by an orphan process?**
   `sudo ss -tlnp | grep :<port>` shows a pid serving the port while systemd reports the
   unit `failed`. `systemctl start` then fails with `unix socket is in use, cannot continue`.
   Example: a `systemctl restart pgbouncer` at 21:58 SIGTERM'd the systemd copy (PID 38745)
   but the start was blocked by polkit, leaving the unit failed — while a second pgbouncer
   (PID 36919) kept serving 6432 the whole time. **The service is actually UP; systemd just
   can't bind its copy.** See `service-conflict-resolution`.

## Signature

Recurring `<svc> restart failed` / `[WARN] Failed to restart <svc>` every N minutes from a
health-check or monitor = treat as a MONITOR CONFIG bug first, not a service outage. The
service is usually actually up (orphan) or was never on this box (ghost name). Diagnose the
failure mode before adding retries.

## Commands

```bash
systemctl cat <svc>                      # "No files found" = ghost name
sudo -n true                             # HAVE_PASSWORDLESS_SUDO or NO_PASSWORDLESS_SUDO
sudo ss -tlnp | grep :<port>             # who actually holds the port
sudo journalctl -u <svc> -n 15           # "unix socket is in use" / polkit error
```
