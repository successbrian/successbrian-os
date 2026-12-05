# Daily Intel Collector Script
# Collects ecosystem-wide activity metrics for training pattern analysis

import json, glob, sqlite3, os
from datetime import datetime, timedelta

DB_PATH = os.path.expanduser("~/.hermes/profiles/altair/state.db")
SESSIONS_DIR = os.path.expanduser("~/sessions")
OUTPUT_DIR = os.path.expanduser("~/.hermes/profiles/altair/daily_intel")

def collect_session_metrics():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    sessions = conn.execute("SELECT COUNT(*) as cnt FROM sessions").fetchone()
    return {"total_sessions": sessions["cnt"]}

def collect_task_metrics():
    # Would connect to people.tasks in production
    return {"task_distribution": {}}

def collect_scrape_events():
    # Would query scrape_logs in production
    return {"events_last_24h": []}

if __name__ == "__main__":
    report = {
        "timestamp": datetime.now().isoformat(),
        "session_metrics": collect_session_metrics(),
        "task_metrics": collect_task_metrics(),
        "scrape_events": collect_scrape_events(),
    }
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fname = f"{OUTPUT_DIR}/daily_intelligence_{datetime.now().strftime('%Y-%m-%d')}.json"
    with open(fname, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Daily intel saved to {fname}")