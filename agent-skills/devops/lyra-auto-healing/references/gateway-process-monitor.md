# Gateway Process Monitor Pattern

**Discovered:** Jul 19, 2026  
**Problem:** Hermes gateway processes running as background processes (not systemd services) are invisible to Lyra's watchdog.

---

## The Blind Spot

Lyra's watchdog (`lyra_watchdog.py`) monitors:
1. `SERVICES` list → `systemctl --user is-active <service>`
2. `WORKER_PATTERNS` list → `pgrep -f <pattern>`

It has **zero visibility** into Hermes gateway processes launched as:
```bash
hermes gateway run --profile oliabo-chicago
hermes gateway run --profile oliabo-nashville
hermes gateway run --profile oliabo-atlanta
```

These ran as plain background processes, crashed ~Jul 14, and Lyra never detected it.

---

## Detection Pattern: Find Gateway PIDs by Profile

```python
import psutil
import os

def find_gateway_processes():
    """Find all Hermes gateway processes and map to profile names."""
    gateways = []
    for proc in psutil.process_iter(['pid', 'cmdline', 'exe']):
        try:
            cmdline = proc.info['cmdline']
            if cmdline and 'hermes' in ' '.join(cmdline) and 'gateway run' in ' '.join(cmdline):
                # Extract profile from --profile <name>
                profile = None
                for i, arg in enumerate(cmdline):
                    if arg == '--profile' and i + 1 < len(cmdline):
                        profile = cmdline[i + 1]
                        break
                gateways.append({
                    'pid': proc.info['pid'],
                    'profile': profile or 'unknown',
                    'cmdline': ' '.join(cmdline)
                })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return gateways

# Output example:
# [
#   {'pid': 12345, 'profile': 'oliabo-chicago', 'cmdline': 'hermes gateway run --profile oliabo-chicago'},
#   {'pid': 12346, 'profile': 'oliabo-nashville', 'cmdline': 'hermes gateway run --profile oliabo-nashville'},
#   {'pid': 12347, 'profile': 'oliabo-atlanta', 'cmdline': 'hermes gateway run --profile oliabo-atlanta'},
#   {'pid': 12348, 'profile': 'altair', 'cmdline': 'hermes gateway run --profile altair'},
# ]
```

---

## Alternative: Map via /proc/PID/fd/ (when psutil unavailable)

```bash
# Find hermes processes
pgrep -f "hermes.*gateway run"

# For each PID, check state.db symlink to find profile
ls -la /proc/12345/fd/ | grep state.db
# lrwx------ 1 user user 64 Jul 19 10:30 12 -> /home/successbrian/.hermes/profiles/oliabo-chicago/state.db

# Extract profile name from path
readlink /proc/12345/fd/12 | sed 's|.*/profiles/\([^/]*\)/state.db|\1|'
# oliabo-chicago
```

---

## Integration into Lyra Watchdog

**Option A: Add to SERVICES list (preferred)**
```bash
# Install each gateway as systemd service
hermes gateway install --profile oliabo-chicago
hermes gateway install --profile oliabo-nashville
hermes gateway install --profile oliabo-atlanta
# Then add to SERVICES list:
# 'hermes-gateway-oliabo-chicago', 'hermes-gateway-oliabo-nashville', 'hermes-gateway-oliabo-atlanta'
```

**Option B: Generic gateway monitor in watchdog loop**
```python
def check_gateway_processes():
    """Check all hermes gateway run processes, map to profiles, verify alive."""
    gateways = find_gateway_processes()
    for gw in gateways:
        if gw['profile'] in EXPECTED_PROFILES:
            if not psutil.pid_exists(gw['pid']):
                log("ERROR", "lyra_watchdog", f"Gateway {gw['profile']} (PID {gw['pid']}) DEAD")
                # Trigger restart via hermes gateway start --profile ...
```

---

## Expected Profiles List (Jul 19, 2026)

| Profile | Purpose | systemd Service |
|---------|---------|-----------------|
| altair | Main Altair agent | hermes-gateway-altair |
| openclaw | OpenClaw agent | openclaw-gateway |
| oliabo-lead | Oliabo lead scout | hermes-gateway-oliabo-lead |
| oliabo-chicago | Oliabo Fresno scout | hermes-gateway-oliabo-chicago |
| oliabo-nashville | Oliabo Fresno scout | hermes-gateway-oliabo-nashville |
| oliabo-atlanta | Oliabo Fresno scout | hermes-gateway-oliabo-atlanta |
| oliabo-duluth | Oliabo MN scout | hermes-gateway-oliabo-duluth |
| oliabo-edina | Oliabo MN scout | hermes-gateway-oliabo-edina |
| oliabo-mankato | Oliabo MN scout | hermes-gateway-oliabo-mankato |
| oliabo-rochester | Oliabo MN scout | hermes-gateway-oliabo-rochester |
| oliabo-worthington | Oliabo MN scout | hermes-gateway-oliabo-worthington |

**Total: 11 systemd services, all monitored by Lyra (Jul 19 fix).**

---

## Verification Commands

```bash
# Check all gateway systemd services
systemctl --user list-units 'hermes-gateway-*' 'openclaw-gateway' --no-pager

# Check gateway processes directly
pgrep -f "hermes.*gateway run"

# Map PIDs to profiles
for pid in $(pgrep -f "hermes.*gateway run"); do
  echo "PID $pid:"
  ls -la /proc/$pid/fd/ 2>/dev/null | grep state.db || echo "  (no state.db fd)"
done
```