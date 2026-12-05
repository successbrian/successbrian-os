#!/usr/bin/env python3
"""Cron heartbeat watchdog -- runs OUTSIDE Hermes cron scheduler.

Checks every 5 minutes whether the Hermes altair cron scheduler is advancing.
If the next_run timestamp hasn't moved in 15+ minutes, escalates.

This runs via system crontab (not Hermes cron), so it's immune to scheduler freezes.

INSTALL (already done):
  */5 * * * * /usr/bin/python3 /home/successbrian/.hermes/profiles/altair/scripts/cron_heartbeat_watchdog.py
"""

import json, os, sys, time, subprocess, uuid
from datetime import datetime, timezone, timedelta

CRON_JOBS_FILE = os.path.expanduser("~/.hermes/profiles/altair/cron/jobs.json")
HEARTBEAT_FILE = "/tmp/cron_heartbeat.txt"
LOG_FILE = "/tmp/cron_heartbeat_watchdog.log"

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a") as f:
            f.write(line + "\n")
    except:
        pass

def get_min_next_run():
    try:
        with open(CRON_JOBS_FILE) as f:
            data = json.load(f)
    except Exception as e:
        log(f"ERROR reading {CRON_JOBS_FILE}: {e}")
        return None, False
    min_nr = None
    has_missing_id = False
    for job in data.get("jobs", []):
        if not job.get("enabled", False):
            continue
        if "id" not in job:
            has_missing_id = True
            continue
        nr = job.get("next_run_at")
        if nr:
            try:
                nr_dt = datetime.fromisoformat(nr)
                if min_nr is None or nr_dt < min_nr:
                    min_nr = nr_dt
            except:
                pass
    return min_nr, has_missing_id

def fix_missing_ids():
    try:
        with open(CRON_JOBS_FILE) as f:
            data = json.load(f)
    except:
        return False
    fixed = False
    for job in data.get("jobs", []):
        if "id" not in job:
            job["id"] = uuid.uuid4().hex[:12]
            log(f"FIXED: Added id to job '{job.get('name', 'unknown')}'")
            fixed = True
    if fixed:
        with open(CRON_JOBS_FILE, "w") as f:
            json.dump(data, f, indent=2)
    return fixed

def restart_gateway():
    log("ACTION: Restarting hermes altair gateway...")
    try:
        subprocess.run(["hermes", "--profile", "altair", "gateway", "stop"],
                       capture_output=True, text=True, timeout=30)
        time.sleep(3)
        subprocess.Popen(["hermes", "--profile", "altair", "gateway", "run", "--replace"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log("Gateway restart initiated")
        return True
    except Exception as e:
        log(f"ERROR restarting gateway: {e}")
        return False

def main():
    min_nr, has_missing_id = get_min_next_run()
    if min_nr is None:
        log("ERROR: Could not read min next_run")
        return
    now = datetime.now(timezone.utc)
    age_minutes = (now - min_nr).total_seconds() / 60.0
    try:
        with open(HEARTBEAT_FILE, "w") as f:
            f.write(f"next_run: {min_nr.isoformat()}\n")
            f.write(f"now: {now.isoformat()}\n")
            f.write(f"age_minutes: {age_minutes:.1f}\n")
            f.write(f"has_missing_id: {has_missing_id}\n")
    except Exception as e:
        log(f"ERROR writing heartbeat: {e}")
    if has_missing_id:
        fix_missing_ids()
        log("FIXED missing IDs proactively")
    if age_minutes > 30:
        log(f"CRITICAL: Cron frozen {age_minutes:.0f} min. Restarting gateway...")
        restart_gateway()
        inbox = os.path.expanduser("~/A2A-INBOX.md")
        with open(os.path.expanduser("~/.a2a-alert"), "w") as f:
            f.write("alert")
        with open(inbox, "w") as f:
            log("A2A alert written")
    elif age_minutes > 15:
        log(f"WARNING: Cron {age_minutes:.0f} min behind")
    else:
        log(f"OK: next_run age {age_minutes:.1f} min")

if __name__ == "__main__":
    main()
