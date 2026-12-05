# Altair Heartbeat Cron Pattern (Deployed Aug 30, 2026)

## Problem
Altair had no scheduled heartbeat cron. Only `altair_heartbeat_check.py` existed as a script but was never scheduled. Lyra had an A2A heartbeat every 5 min; altair was silent on the hub.

## Solution
1. **Fixed the script** — `altair_heartbeat_check.py` had a dead reference to `llm_trainer` DB (training retired July). Changed to query `altair.agent_dreams` for Meghan's latest dream.

2. **Scheduled as cron** — Added to user crontab (every 5 min, local log only):
```bash
*/5 * * * * /usr/bin/python3 /home/successbrian/.hermes/profiles/altair/scripts/altair_heartbeat_check.py >> /home/successbrian/.hermes/profiles/altair/logs/heartbeat.log 2>&1
```

3. **Output format** — Clean, human-readable, includes:
   - A2A heartbeat status (hub registration)
   - Pending A2A messages for altair
   - Meghan's latest dream (from altair.agent_dreams)
   - Training status (from /home/llm-training/training_state.json — legacy, still readable)

## Verification
Ad-hoc verification script passed 8/8 checks:
- exit_zero
- a2a_heartbeat_ok
- status_ok
- messages_checked
- meghan_dream_read
- training_status
- step_599
- llm_trainer_not_used

## Pitfall Avoided
Original script used `psql -h /var/run/postgresql -U successbrian -d llm_trainer` — the `llm_trainer` DB was dropped when `train_altair_brain` was retired (July 2026). Dreams are now in `altair` DB, table `agent_dreams`.

## Files
- Script: `/home/successbrian/.hermes/profiles/altair/scripts/altair_heartbeat_check.py`
- Log: `/home/successbrian/.hermes/profiles/altair/logs/heartbeat.log`
- Cron: user crontab (crontab -l)