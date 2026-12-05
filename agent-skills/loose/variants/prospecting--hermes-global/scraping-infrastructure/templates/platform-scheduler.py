#!/usr/bin/env python3
"""
Scraping Platform Scheduler — cron replacement for remote scraping boxes.
Runs as a background process (systemd), executing pipeline jobs on schedule.
Self-healing: handles missed runs, logs everything, auto-rotates logs.

Usage:
  # Run directly (foreground)
  python3 platform-scheduler.py

  # As systemd user service (recommended)
  # See scraping-infrastructure SKILL.md for service file
"""
import os, sys, time, json, subprocess, logging
from datetime import datetime, timedelta

BASE_DIR = os.path.expanduser("~/scraping-platform")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# Schedule: (hour, minute, task_name, script_path, description)
# Script paths relative to BASE_DIR/pipelines/
SCHEDULE = [
    (7,  0,  "city-tagger",       "obituaries/city-tagger.py",             "Tag obits by city/region"),
    (8,  0,  "legacy-nationwide",  "obituaries/legacy-nationwide.py",       "Legacy.com nationwide obits"),
    (8,  30, "extractor",          "enrichment/extractor.py",                "Extract survivors from raw"),
    (9,  0,  "obit-miner",         "obituaries/obit-miner-v2.py",           "Pioneer Press local MN"),
    (10, 30, "legacy-guestbook",   "obituaries/legacy-guestbook-scraper.py 500", "Scrape guestbook tributes"),
    (11, 0,  "email-quality",      "enrichment/email-quality-manager.py",    "Quality check emails"),
    (12, 0,  "health-check",       "enrichment/lead-cross-enricher.py --check", "Pipeline health"),
    (14, 0,  "guestbook-2",        "obituaries/legacy-guestbook-scraper.py 500", "Afternoon guestbook"),
    (16, 0,  "guestbook-3",        "obituaries/legacy-guestbook-scraper.py 500", "Evening guestbook"),
]

STATE_FILE = os.path.join(BASE_DIR, "data", "scheduler_state.json")
CHECK_INTERVAL = 30  # seconds between checks

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE) as f:
                return json.load(f)
        except:
            pass
    return {}

def save_state(state):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, 'w') as f:
        json.dump(state, f)

def should_run(hour, minute, last_run):
    now = datetime.now()
    current_minutes = now.hour * 60 + now.minute
    target_minutes = hour * 60 + minute
    diff = abs(current_minutes - target_minutes)
    if diff > 2:
        return False
    if last_run:
        last_date = datetime.fromtimestamp(last_run)
        if last_date.date() == now.date():
            return False
    return True

def run_task(task_name, script, description):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_file = os.path.join(LOG_DIR, f"{task_name}.log")
    
    print(f"[{timestamp}] Running: {description} ({task_name})")
    
    script_path = os.path.join(BASE_DIR, "pipelines", script)
    if not os.path.exists(script_path):
        print(f"  SKIP: script not found at {script_path}")
        return
    
    result = subprocess.run(
        ["python3", script_path],
        capture_output=True, text=True, timeout=1800
    )
    
    with open(log_file, 'a') as f:
        f.write(f"\n{'='*60}\n")
        f.write(f"Run at {timestamp}\n")
        f.write(f"Exit code: {result.returncode}\n")
        if result.stdout:
            f.write(f"STDOUT:\n{result.stdout}\n")
        if result.stderr:
            f.write(f"STDERR:\n{result.stderr}\n")
    
    status = "OK" if result.returncode == 0 else f"FAIL ({result.returncode})"
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {task_name}: {status}")

def rotate_logs():
    now = time.time()
    for f in os.listdir(LOG_DIR):
        path = os.path.join(LOG_DIR, f)
        if os.path.isfile(path) and f.endswith('.log'):
            age_days = (now - os.path.getmtime(path)) / 86400
            if age_days > 7:
                os.remove(path)
                print(f"  Rotated: {f}")

def main():
    print("=" * 60)
    print(f"SCRAPING PLATFORM SCHEDULER — {os.uname().nodename}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    state = load_state()
    last_rotation_day = 0
    
    while True:
        now = datetime.now()
        
        if now.weekday() == 0 and now.day != last_rotation_day:
            rotate_logs()
            last_rotation_day = now.day
        
        for hour, minute, task_name, script, desc in SCHEDULE:
            last_run = state.get(task_name)
            if should_run(hour, minute, last_run):
                run_task(task_name, script, desc)
                state[task_name] = time.time()
                save_state(state)
        
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\nScheduler stopped at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
