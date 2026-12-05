# Cron Heartbeat Watchdog — External Cron Scheduler Monitor

Installed Jul 13, 2026 after the scheduler froze for 48+ hours (165 jobs stuck).

## What It Is

A Python script that runs via **system crontab** (not Hermes cron) every 5 minutes.
Checks whether the Hermes cron scheduler is advancing. If frozen >30 minutes, restarts the gateway and writes an A2A alert.

## Design Principle

The Hermes cron scheduler has a known failure mode: one malformed job entry (missing `id` field) crashes `get_due_jobs()` and freezes the entire scheduler. Lyra cannot detect this because she runs ON the same scheduler.

This watchdog runs outside Hermes entirely:
- System crontab — immune to Hermes scheduler freezes
- Python stdlib only — no Hermes imports, no venv required
- Minimal — reads one JSON file, writes one log line

## Installation

```
cat >> ~/.crontab << 'EOF'
*/5 * * * * /usr/bin/python3 /home/successbrian/.hermes/profiles/altair/scripts/cron_heartbeat_watchdog.py
EOF
crontab ~/.crontab
```

## What It Checks

1. Opens `~/.hermes/profiles/altair/cron/jobs.json`
2. Finds the minimum `next_run_at` across all enabled jobs with valid `id` fields
3. If `next_run_at` is >30 minutes in the past: restarts the gateway and writes A2A alert
4. If >15 minutes: logs a warning (escalation level but no action)
5. **Preventative:** Scans for jobs missing `id` fields and adds them automatically

## Heartbeat File

Writes to `/tmp/cron_heartbeat.txt`:
```
next_run: 2026-07-13T19:02:13.206277-05:00
now: 2026-07-14T00:00:50.373001+00:00
age_minutes: -1.4
has_missing_id: False
```

## Log File

Writes to `/tmp/cron_heartbeat_watchdog.log`:
```
[2026-07-13 19:00:50] OK: next_run age -1.4 min
```

## Cold Start / First Run

Run manually to establish the first heartbeat file:
```bash
/usr/bin/python3 /home/successbrian/.hermes/profiles/altair/scripts/cron_heartbeat_watchdog.py
```

## Limitations

- Only monitors the `altair` profile's cron scheduler
- Does NOT check Mavity's heartbeat on Node Zero (future work)
- Can restart the gateway but cannot fix a dead Hermes process if the Python binary itself is broken
