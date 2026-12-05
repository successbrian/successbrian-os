# Cron Scheduler Freeze — Missing Job IDs (Jul 13, 2026)

## Symptoms
- `hermes cron status` shows `Next run` in the past (e.g., Jul 11 when it's Jul 13)
- `hermes cron tick` crashes with `KeyError: 'id'` on line 1066 of `cron/jobs.py`
- All 165+ cron jobs frozen regardless of schedule
- No bus reports, no night shifts, no Lyra health checks

## Root Cause
Six jobs in `~/.hermes/profiles/altair/cron/jobs.json` were missing `id` fields:

1. `summit-monday-execution`
2. `dollar-reconciliation`
3. `summit-graveyard-cleanup`
4. `summit-content-strategy`
5. `daily-distill-prep`
6. `daily-knowledge-distill`

These were added by an external script that bypassed Hermes' cron creation API. The `get_due_jobs()` function in `/cron/jobs.py` line 1066 crashes on the first job without an `id`, which blocks the tick entirely. Since the scheduler picks the MINIMUM next_run across ALL jobs, one crash freezes everything.

## Fix
1. **Add missing IDs:** Generate UUIDs for each missing-id job:
   ```python
   import uuid
   job["id"] = uuid.uuid4().hex[:12]
   ```

2. **Restart the gateway:**
   ```bash
   hermes --profile altair gateway stop
   sleep 3
   hermes --profile altair gateway run --replace
   ```

3. **Verify:** `hermes cron status` should show `Next run` in the near future.

## Prevention
- The `cron_heartbeat_watchdog.py` script (runs via system crontab every 5 min) auto-detects and fixes missing IDs before they cause a crash.
- Lyra should also check for this pattern, but Lyra's gateway was also frozen (circular dependency).

## Note
The same missing-ID issue can affect ANY Hermes profile (lyra, dealsdesk, etc.). Check all profiles with cron jobs when this happens.
