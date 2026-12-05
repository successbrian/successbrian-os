#!/usr/bin/env python3
"""
saturday_gate.py - Cron gate wrapper for Saturday deliberation.

Only executes the real deliberation runner on Saturdays 8am-12pm CT.
Exits silently (code 0) outside the window so cron doesn't alert.
"""

import sys
import os
import datetime
import subprocess

# Timezone handling - use system TZ or default to America/Chicago
TZ_NAME = os.environ.get("SATURDAY_DELIBERATION_TZ", "America/Chicago")

def is_saturday_window():
    """Check if current time is Saturday 8:00-11:59 in target timezone."""
    try:
        import zoneinfo
        tz = zoneinfo.ZoneInfo(TZ_NAME)
    except Exception:
        # Fallback: assume system timezone is correct
        tz = datetime.datetime.now().astimezone().tzinfo
    
    now = datetime.datetime.now(tz)
    
    # Saturday = 5 (Monday=0)
    if now.weekday() != 5:
        return False
    
    # 8am <= hour < 12pm
    if not (8 <= now.hour < 12):
        return False
    
    return True

def main():
    if not is_saturday_window():
        # Silent exit - no output, code 0 = cron success, no alert
        sys.exit(0)
    
    # Inside window - exec the real runner
    runner_path = os.path.join(
        os.path.dirname(__file__), 
        "saturday_deliberation.py"
    )
    
    if not os.path.exists(runner_path):
        print(f"ERROR: Runner not found at {runner_path}", file=sys.stderr)
        sys.exit(1)
    
    # Replace this process with the runner
    os.execv(sys.executable, [sys.executable, runner_path] + sys.argv[1:])

if __name__ == "__main__":
    main()