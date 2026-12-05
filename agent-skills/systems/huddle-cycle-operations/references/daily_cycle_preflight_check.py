#!/usr/bin/env python3
"""Pre-flight check for the Huddle Management daily cycle.

Run BEFORE executing daily_cycle.py to verify the environment is clean.
Checks: stuck sessions, concurrent processes, DB schema, local VP profiles,
disk space, A2A hub health.

Usage:
    python3 references/daily_cycle_preflight_check.py
Exit code: 0 = all clear, 1 = issues found
"""
import os
import sys
import shutil
import subprocess

PROFILES_DIR = os.path.expanduser("~/.hermes/profiles")
REPORT_DIR = "/tmp"

def check_stuck_sessions():
    """Check for stuck status='active' rows in huddle_sessions."""
    import psycopg2
    try:
        conn = psycopg2.connect(host="localhost", user="successbrian", database="ecosystem_central")
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM public.huddle_sessions WHERE status='active'")
        active_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM public.huddle_sessions WHERE status='active' AND rounds_total=0")
        orphaned_count = cur.fetchone()[0]
        cur.close()
        conn.close()
        print(f"  Stuck active sessions: {active_count} (orphaned with rounds_total=0: {orphaned_count})")
        return active_count == 0
    except Exception as e:
        print(f"  DB ERROR checking stuck sessions: {e}")
        return False

def check_concurrent_process():
    """Check no daily_cycle.py is already running."""
    try:
        result = subprocess.run(["ps", "-eo", "pid,cmd"], capture_output=True, text=True)
        matches = [l for l in result.stdout.splitlines() if "daily_cycle.py" in l and "grep" not in l]
        print(f"  Concurrent daily_cycle.py processes: {len(matches)}")
        return len(matches) == 0
    except Exception:
        return False

def check_db_schema():
    """Verify all 13 huddle DB tables exist."""
    import psycopg2
    tables = [
        "huddle_sessions", "huddle_requests", "huddle_agenda_items",
        "huddle_agreements", "huddle_tasks", "huddle_messages",
        "huddle_followups", "vp_huddle_minimums", "ecosystem_services",
        "vp_training_needs", "knowledge_bridge", "agent_messages",
        "agent_dreams",
    ]
    try:
        conn = psycopg2.connect(host="localhost", user="successbrian", database="ecosystem_central")
        cur = conn.cursor()
        missing = []
        for t in tables:
            cur.execute(f"SELECT to_regclass('public.{t}')")
            if not cur.fetchone()[0]:
                missing.append(t)
        cur.close()
        conn.close()
        print(f"  DB tables: {len(tables) - len(missing)}/{len(tables)} exist")
        if missing:
            print(f"  MISSING: {missing}")
        return len(missing) == 0
    except Exception as e:
        print(f"  DB ERROR checking schema: {e}")
        return False

def check_local_profiles():
    """Verify at least one local VP profile exists (meghan-alpha is Gamma-node)."""
    vp_agents = ["dealsdesk", "oliabo-lead", "trafficstreemz", "vera", "real-estate-lead", "lyra"]
    found = [vp for vp in vp_agents if os.path.isdir(os.path.join(PROFILES_DIR, vp))]
    print(f"  Local VP profiles: {len(found)}/{len(vp_agents)} ({found})")
    print(f"  meghan-alpha: absent (Gamma-node, correctly skipped by daily_cycle.py)")
    return len(found) > 0

def check_disk_space():
    """Check disk usage is below 85% threshold."""
    stat = shutil.disk_usage("/")
    pct = (stat.used / stat.total) * 100
    print(f"  Disk usage: {pct:.1f}% ({stat.free / (1024**3):.0f}G free)")
    return pct < 85

def check_a2a_hub():
    """Check A2A hub is responsive (agents/list returns >=10 agents)."""
    import json, urllib.request
    try:
        req = urllib.request.Request(
            "http://100.118.196.66:18087/",
            data=b'{"jsonrpc":"2.0","method":"agents/list","id":1}',
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        resp = urllib.request.urlopen(req, timeout=10)
        data = json.loads(resp.read())
        count = len(data.get("result", {}).get("agents", []))
        print(f"  A2A hub: {count} agents registered")
        return count >= 10
    except Exception as e:
        print(f"  A2A hub ERROR: {e}")
        return False

def main():
    print("=== Huddle Daily Cycle Pre-flight Check ===")
    print(f"  Timestamp: {os.popen('date -Iseconds').read().strip()}")
    print()

    checks = []
    print("[1/6] Checking for stuck huddle sessions...")
    checks.append(("stuck_sessions", check_stuck_sessions()))
    print("[2/6] Checking for concurrent daily_cycle process...")
    checks.append(("concurrent_process", check_concurrent_process()))
    print("[3/6] Checking DB schema...")
    checks.append(("db_schema", check_db_schema()))
    print("[4/6] Checking local VP profiles...")
    checks.append(("local_profiles", check_local_profiles()))
    print("[5/6] Checking disk space...")
    checks.append(("disk_space", check_disk_space()))
    print("[6/6] Checking A2A hub health...")
    checks.append(("a2a_hub", check_a2a_hub()))

    print()
    failed = [name for name, ok in checks if not ok]
    if failed:
        print(f"⚠️  {len(failed)} check(s) FAILED: {failed}")
        print("   Investigate before running the daily cycle.")
        return 1
    else:
        print("✅ All pre-flight checks passed. Safe to run daily_cycle.py")
        return 0

if __name__ == "__main__":
    sys.exit(main())
