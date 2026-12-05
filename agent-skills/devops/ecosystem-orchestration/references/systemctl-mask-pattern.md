# Systemctl Mask Pattern — Preventing Unwanted Service Respawning

## When to Use
When `systemctl stop` + `disable` is insufficient to kill a service permanently — it keeps respawning via timers, sockets, dependencies, or unknown triggers.

## The Pattern

```bash
# Step 1: Mask it (prevents ANY start, even manual)
sudo systemctl mask service-name@{1..4}

# Step 2: Stop current instances
sudo systemctl stop service-name@{1..4}

# Step 3: Kill any orphan processes that escaped systemd
pgrep -af "service_pattern" | grep -v grep | awk '{print $1}' | xargs sudo kill -9

# Step 4: Verify only healthy services remain
systemctl list-units --all | grep service-name | grep running
```

## Why Mask Works When Disable Doesn't
- `disable` only removes symlinks from `multi-user.target.wants/` — the service can still be started by timers, sockets, or `systemctl start`
- `mask` creates a symlink to `/dev/null` — any attempt to start the service (manual, timer, dependency) hits `/dev/null` and fails silently
- Masked services show as `loaded masked inactive dead` — they cannot be started until unmasked

## Proven On
- MSV workers (Aug 8, 2026): `msv-worker@{1..4}` disabled but respawned within minutes. `mask` + `stop` permanently killed them. 19 scraper processes → 4 healthy Chromium scrapers.

## Pitfalls
- Don't mask services that other services depend on — check `systemctl list-dependencies` first
- Masked services still appear in `list-units --all` but with status `masked`
- To unmask: `sudo systemctl unmask service-name`
