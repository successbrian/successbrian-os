# Cron Scheduler Freeze — Diagnosis & Recovery

## When Cron Jobs Stop Firing

If no cron jobs have fired for hours and `hermes cron status` shows `Next run` in the past:

### Step 1: Confirm the freeze

```bash
hermes cron status
# Look for: "Next run: 2026-07-11T11:58:49..." (a date in the past)
```

### Step 2: Check for missing `id` fields (most common cause Jul 2026)

```bash
python3 -c "
import json, uuid, os
cron_dir = os.path.expanduser('~/.hermes/profiles/altair/cron')
with open(os.path.join(cron_dir, 'jobs.json')) as f:
    data = json.load(f)
missing = [(i, j.get('name','?')) for i,j in enumerate(data.get('jobs',[])) if 'id' not in j]
if missing:
    print(f'FOUND {len(missing)} jobs missing id field:')
    for idx, name in missing:
        print(f'  Index {idx}: {name}')
else:
    print('All jobs have id fields. Try checking for stuck next_run instead.')
"
```

`hermes cron tick` crashes with `KeyError: 'id'` at `/cron/jobs.py:1066` on any job without an `id` field. One malformed entry kills the entire scheduler.

### Step 3: Fix missing IDs

```bash
python3 -c "
import json, uuid, os, shutil
from datetime import datetime

cron_dir = os.path.expanduser('~/.hermes/profiles/altair/cron')
jobs_file = os.path.join(cron_dir, 'jobs.json')
backup = jobs_file + f'.bak.{datetime.now().strftime(\"%Y%m%d-%H%M%S\")}'
shutil.copy2(jobs_file, backup)
print(f'Backup: {backup}')

with open(jobs_file) as f:
    data = json.load(f)
for job in data.get('jobs', []):
    if 'id' not in job:
        job['id'] = uuid.uuid4().hex[:12]
        print(f'Fixed: {job.get(\"name\", \"?\")}')
with open(jobs_file, 'w') as f:
    json.dump(data, f, indent=2)
"
```

### Step 4: Restart the gateway

```bash
# Kill any existing altair gateway
hermes --profile altair gateway stop
sleep 3
# Start fresh
hermes --profile altair gateway run --replace
sleep 5
# Verify
hermes cron status
# Should show Next run in the future
```

### Step 5: Also fix other profiles' cron files

The same missing-ID issue can affect any Hermes profile with cron jobs. Check lyra, dealsdesk, and any profile that has scheduled jobs.

### Step 6: Restore critical delivery paths

After unfreezing:
- Bus reports need `deliver: local` (Hermes cron can't deliver to Telegram directly)
- Re-enable any OpenClaw bridge jobs that may have been disabled (`bus-report-forwarder`, `deal-alert-forwarder`)
- Run `hermes cron run <job_id>` for critical missed jobs, or wait for next scheduled slot

## Verification

```bash
hermes cron status
# Expected: ✓ Gateway is running — cron jobs will fire automatically
#            Next run: 2026-07-13T18:55:00-05:00 (a future date)

# Also tick manually to confirm no crash
hermes cron tick  # Should complete without error
```

## Prevention

### Today's Lesson (Aug 8, 2026): fallback_providers Empty Array

A second freeze cause discovered: `fallback_providers: []` (empty) in `~/.hermes/config.yaml`. When DeepSeek returns 402 (Insufficient Balance), the cron ticker has zero recovery path. Every LLM call fails → every cron job that needs an LLM fails. Symptom: "Tick error: 'expr'" repeated in journalctl every tick.

**Fix:**
1. Patch config.yaml: `fallback_providers: ["kilocode", "ollama"]`
2. External restart: `systemctl --user restart hermes-cron-ticker` (gateway cannot restart itself)
3. Verify: `systemctl --user status hermes-cron-ticker` — should show new PID with no tick errors

**Prevention:** Never leave fallback_providers empty. Minimum: `["ollama"]` for local fallback.

The external watchdog (`cron_heartbeat_watchdog.py`) detects all freeze causes:
1. Auto-fixes missing `id` fields before they cause crashes
2. Restarts the gateway if `next_run` is >30 min old
3. Detects repeated "Tick error" patterns and alerts
4. Writes A2A alert when it takes action

It runs via system crontab (not Hermes cron), so it's immune to the same scheduler freeze.

**Rule:** Never add jobs to `jobs.json` by editing the file directly or via scripts. Always use `hermes cron create` or the `cronjob()` tool. Script-injected jobs are the #1 source of malformed entries.
