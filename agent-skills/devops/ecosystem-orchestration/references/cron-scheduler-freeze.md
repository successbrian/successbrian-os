# Cron Scheduler Freeze — Root Cause & Recovery

## Incident (Jul 11-13, 2026)
The Hermes cron scheduler stopped firing for ~48 hours. No jobs executed. No bus reports were delivered. No one noticed until Brian asked about the missing 6:30am report.

## Root Cause
**6 jobs in `jobs.json` were missing `id` fields.** The `get_due_jobs()` function in `cron/jobs.py` crashes with `KeyError: 'id'` on the first job without an `id` field. Since the scheduler processes jobs sequentially and `next_run_at` is the MINIMUM across ALL jobs, one crash freezes the entire queue.

**The 6 orphan jobs** (added by a script that bypassed Hermes' cron creation API):
- summit-monday-execution
- dollar-reconciliation
- summit-graveyard-cleanup
- summit-content-strategy
- daily-distill-prep
- daily-knowledge-distill

## Symptoms
- `hermes cron status` shows `Next run` in the past (e.g., Jul 11 when current date is Jul 13)
- `hermes cron tick` crashes with `KeyError: 'id'`
- Gateway processes are running but no jobs fire
- All profiles affected (Altair, Lyra, DealsDesk) — they all share the same scheduler

## Detection
Check `hermes cron status` — if `Next run` is more than 1 hour in the past, the scheduler is frozen.
Check `hermes cron tick` — if it crashes with KeyError, find the malformed job.

## Recovery
```bash
# 1. Find jobs missing IDs
python3 -c "
import json
with open('~/.hermes/profiles/altair/cron/jobs.json') as f:
    data = json.load(f)
for job in data.get('jobs', []):
    if 'id' not in job:
        print(f'Missing ID: {job.get(\"name\", \"?\")}')
"

# 2. Add missing IDs
python3 -c "
import json, uuid
with open('~/.hermes/profiles/altair/cron/jobs.json') as f:
    data = json.load(f)
for job in data.get('jobs', []):
    if 'id' not in job:
        job['id'] = uuid.uuid4().hex[:12]
with open('~/.hermes/profiles/altair/cron/jobs.json', 'w') as f:
    json.dump(data, f, indent=2)
"

# 3. Restart gateway
hermes --profile altair gateway stop
hermes --profile altair gateway run --replace &
sleep 5
hermes cron status  # Should show current timestamp as next_run
```

## Prevention
The external cron heartbeat watchdog (`cron_heartbeat_watchdog.py`) runs via system crontab every 5 minutes. It auto-fixes missing IDs and restarts the gateway if frozen >30 minutes. This is immune to Hermes scheduler freezes because it runs on system crond.

See `references/cron-heartbeat-watchdog.md` for the watchdog setup.
