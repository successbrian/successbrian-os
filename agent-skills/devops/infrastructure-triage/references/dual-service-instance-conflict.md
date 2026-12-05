---
name: infrastructure-triage/references/dual-service-instance-conflict
description: Dual systemd instance conflict pattern — when both system-level and user-level service units for the same binary run simultaneously, causing port/API conflicts (Telegram 409, port binding failures). Captured from K11 successbrian-svc incident (2026-09-02).
---

# Dual systemd Instance Conflict Pattern

## Root cause (two-line summary)

1. A service exists as BOTH a system-level unit (`/etc/systemd/system/<name>.service`) AND a user-level unit (`~/.config/systemd/user/<name>.service`).
2. Both units point to the SAME binary and can be started independently. When both run, they conflict on network resources (Telegram `getUpdates`, port binds, etc.).

## Symptom signature

- Service appears `active (running)` in `systemctl status` but logs show repeated API conflicts (HTTP 409, address already in use, etc.)
- `systemctl list-units --type=service --state=running` shows only ONE instance of the service name
- `journalctl -u <name>` shows the service starting twice with different PIDs at different times
- Duplicate polling of external APIs (Telegram `getUpdates` returning 409, webhook conflicts)

## Diagnosis recipe

```bash
# 1. Check for BOTH system and user units
systemctl list-units --type=service --state=running | grep <name>
systemctl --user list-units --type=service --state=running | grep <name>

# 2. Compare PIDs and start times
systemctl status <name>
systemctl --user status <name>

# 3. Check if they're the same binary
cat /proc/<PID>/cmdline | tr "\0" " "
```

## Fix — kill the newer/duplicate instance

```bash
# Stop the user-level instance (usually the newer spawn)
systemctl --user stop <name>

# Verify only system-level remains
systemctl --user is-active <name>    # should say 'inactive'
systemctl is-active <name>           # should say 'active'
```

**Rule:** The system-level unit (`/etc/systemd/system/`) is the canonical instance. User-level units (`~/.config/systemd/user/`) for the same service name are duplicates — stop and disable them.

## Prevention

- Audit services that have both system and user unit files: `systemctl list-unit-files | grep <name>`
- If a service only needs one instance, remove or disable the redundant unit file
- Add a comment in the surviving unit file noting the duplicate was removed to prevent future re-spawn

## Related patterns

- `ollama-llama-server-zombie.md` — multi-unit respawn storms (similar principle: multiple units controlling the same binary)
- `production-monitoring-resilience` — when monitoring shows "healthy" but behavior is wrong, check for duplicate processes
