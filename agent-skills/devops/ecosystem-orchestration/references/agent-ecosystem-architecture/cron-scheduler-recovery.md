# Cron Scheduler Recovery — July 6, 2026

## Root Cause
The Hermes cron scheduler picks the **minimum** next_run across ALL enabled jobs. If even one job has a stale next_run in the past, the entire scheduler waits for that date. 19 old eagle scout crons had last_run on June 27 and next_run also set to June 27. These dates never advanced because the scheduler couldn't process ticks with the minimum date already in the past.

## Symptoms
- `hermes cron status` shows "Next run: 2026-06-27" (weeks ago)
- No cron jobs have fired in days
- Gateway shows "Cron ticker started" then "Cron ticker stopped" in old logs
- `altair.agent_dreams` table has zero entries from night shift windows

## Recovery Procedure

```python
import json, os
from datetime import datetime, timezone, timedelta

path = os.path.expanduser("~/.hermes/profiles/altair/cron/jobs.json")
now = datetime.now().astimezone()
four_hours_ago = now - timedelta(hours=4)

with open(path) as f:
    data = json.load(f)
jobs = data if isinstance(data, list) else data.get("jobs", [])

recovered = 0
for j in jobs:
    if not j.get("enabled", True): continue
    nr = j.get("next_run_at", "")
    if not nr: continue
    try: nr_dt = datetime.fromisoformat(nr)
    except: continue
    
    if nr_dt < four_hours_ago:
        name = j.get("name", "")
        # Pause legacy scouts, advance night shift jobs
        if "scout" in name.lower() or "tracey" in name.lower():
            j["enabled"] = False
            j["paused_reason"] = "Stale June 27 job — paused by Lyra"
        else:
            j["next_run_at"] = now.isoformat()
            recovered += 1

if recovered > 0:
    import shutil
    shutil.copy(path, path + ".lyra_bak")
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
```

Then restart the gateway:
```bash
systemctl --user restart hermes-gateway.service
hermes cron status  # Verify Next run is near-future
```

## Prevention
Lyra runs `lyra_cron_health.py` daily at 00:30. Same logic, automated. Checks for stuck jobs >4 hours old. Auto-advances night shift jobs. Logs to `altair.system_logs`.
