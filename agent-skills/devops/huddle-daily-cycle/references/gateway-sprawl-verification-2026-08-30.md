# Gateway Sprawl Verification (Aug 30 2026)

## Context
`scan_for_upgrade_potentials()` in `huddle_management.py` flags gateway processes not backed
by any systemd unit. Before acting on this finding, verify it's a true orphan — not a
legitimate process in a layer the scanner might have missed.

## The Dual-Layer Fleet (K11-Alpha, Aug 30 2026)

| Layer | Count | PPID | Flag | Units |
|-------|-------|------|------|-------|
| System-level (`systemctl`) | 26 | 1 | `--replace` (no `--profile`) | `hermes-gateway-*.service` |
| User-level (`systemctl --user`) | 12 | 1825 | `--profile <name>` | `hermes-gateway-*.service` |

The user-level layer (spawned by `cron_ticker.py`) is the one actually serving registered
A2A agents. The scanner collects MainPIDs from BOTH layers — a process is "managed" if its
PID appears as a MainPID in either layer.

## Verification Script

```python
import subprocess, re

ps = subprocess.run(["ps", "-eo", "pid,ppid,cmd"], capture_output=True, text=True)
gw_pids = []
for line in ps.stdout.splitlines():
    if "gateway run" in line and "grep" not in line and "shlex" not in line:
        parts = line.split(None, 1)
        if parts:
            try:
                gw_pids.append(int(parts[0]))
            except ValueError:
                pass

managed = set()
# System-level units
units = subprocess.run(["systemctl", "list-units", "--all", "--no-pager"], capture_output=True, text=True)
for unit in sorted(set(re.findall(r"hermes-gateway-[a-z0-9-]+\.service", units.stdout))):
    mp = subprocess.run(["systemctl", "show", "-p", "MainPID", "--value", unit], capture_output=True, text=True)
    try:
        pid = int(mp.stdout.strip())
        if pid > 0:
            managed.add(pid)
    except ValueError:
        pass
# User-level units
user_units = subprocess.run(["systemctl", "--user", "list-units", "--all", "--no-pager"], capture_output=True, text=True)
for unit in sorted(set(re.findall(r"hermes-gateway-[a-z0-9-]+\.service", user_units.stdout))):
    mp = subprocess.run(["systemctl", "--user", "show", "-p", "MainPID", "--value", unit], capture_output=True, text=True)
    try:
        pid = int(mp.stdout.strip())
        if pid > 0:
            managed.add(pid)
    except ValueError:
        pass

unmanaged = [p for p in gw_pids if p not in managed]
print(f"Total gateway processes: {len(gw_pids)}")
print(f"Managed (system+user): {len(managed)}")
print(f"Unmanaged (truly orphaned): {len(unmanaged)}")
```

## Parent Process Investigation

For each unmanaged PID, check the parent before acting:

```bash
# Check the unmanaged process and its parent
ps -o pid,ppid,cmd -p <unmanaged_pid>
ps -o pid,ppid,cmd -p <ppid>
```

If the parent is `cron_ticker.py` (the altair profile's cron ticker, PID 38215 on K11-Alpha),
killing the child gateway will NOT prevent respawn — the cron ticker will re-spawn it on the
next tick. The proper fix is to create a systemd user-level unit for the profile.

## Aug 30 2026 Finding

- **1 unmanaged gateway**: PID 44317
  - Command: `hermes --profile arbitrage-scout gateway run`
  - Parent: PID 38215 (`cron_ticker.py` in altair profile)
  - No systemd unit exists for `arbitrage-scout`
- The `arbitrage-scout` profile's cron jobs haven't fired since July 11 (cron scheduler may
  not be active in that profile)
- Deduped to existing pending request `2f1c4e99-f166-4e1c-89bf-ad940fd10647` ("Unmanaged gateway processes", target: lyra)

## Key Lesson
Do NOT kill unmanaged gateway PIDs blindly. Investigate the parent first. If parented by
a respawning script, create a systemd unit — don't kill children.