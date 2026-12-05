# Telegram Spam Fix - July 10, 2026

## Problem
Lyra's watchdog was spamming Telegram with console output on every 10-minute cycle.

## Root Cause
The script had `print()` statements at line 442-443:
```python
if total_fixed > 0:
    print(f"Lyra: fixed {total_fixed} issues...")
```

When running with `--no_agent`, stdout gets captured and delivered to Telegram via the OpenClaw bridge.

## Fix
Removed all `print()` statements. The script now logs ONLY to PostgreSQL via the `log()` function.

## Key Lesson
**no_agent scripts must be completely silent.** Any stdout becomes a Telegram message. 
If notification is needed, use `altair.agent_daily_status` with `needs_brian=true` for escalation.

## File Modified
- `/home/successbrian/.hermes/profiles/altair/scripts/lyra_watchdog.py` 
- Removed lines 441-443 (print statement)

## Verification
After fix, cron jobs show "error" status (no Telegram delivery target) but the script runs silently without spamming.