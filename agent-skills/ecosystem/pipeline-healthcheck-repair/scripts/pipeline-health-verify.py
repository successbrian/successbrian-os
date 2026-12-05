#!/usr/bin/env python3
"""Pipeline Health Check Verification Script

Systematically verifies all deliverables of a pipeline health check run.
Run after any pipeline_health_check to confirm logging, escalation, and
monitoring data integrity.

Usage:
    python3 scripts/pipeline-health-verify.py [--hours N]
    VERIFY_HOURS=12 python3 scripts/pipeline-health-verify.py

Checks (all must PASS for verification to exit 0):
    1. monitoring_system_health entry exists (altair DB)
    2. monitoring_system_health entry exists (ecosystem_central DB)
    3. knowledge_bridge escalation delivered (exact message match)
    4. velocity_events stale across all streams (>threshold days)
    5. pipeline_health cron stall (0 entries in last N hours)
    6. A2A-OUTBOX.md contains escalation entry
    7. Vera enricher process running (orphaned/unsupervised expected)
    8. Thatsthem scrapers running (unsupervised expected)

Pitfall: velocity_events staleness check uses EXTRACT(EPOCH FROM age(...))/86400
to compute days — DO NOT pattern-match on raw timestamp strings (the word
'days' does not appear in SELECT MAX(timestamp) output).
"""
import subprocess
import sys
import os
import json
from datetime import datetime

DEFAULT_HOURS = 6

def run_psql(db, query):
    cmd = f"psql -h /var/run/postgresql -U successbrian -d {db} -c \"{query}\" -t -A 2>&1"
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
    return r.stdout.strip(), r.returncode

def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] {name}")
    if not ok:
        print(f"       detail: {str(detail)[:200]}")
    return ok

def main():
    hours = int(os.environ.get("VERIFY_HOURS", DEFAULT_HOURS))
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    check_name = f"pipeline_health_check_{timestamp}"

    print(f"Verifying: {check_name} (window: last {hours}h)\n")
    results = {}
    all_ok = True

    # 1. Altair monitoring_health entry
    out, rc = run_psql("altair", f"SELECT id FROM monitoring_system_health WHERE check_name='{check_name}';")
    ok = rc == 0 and len(out) > 0
    all_ok &= check("altair monitoring_health entry", ok, out)
    results["altair_monitoring"] = out

    # 2. Ecosystem_central monitoring_health entry
    out, rc = run_psql("ecosystem_central", f"SELECT id FROM monitoring_system_health WHERE check_name='{check_name}';")
    ok = rc == 0 and len(out) > 0
    all_ok &= check("ecosystem_central monitoring_health entry", ok, out)
    results["ecosystem_monitoring"] = out

    # 3. knowledge_bridge escalation
    out, rc = run_psql("ecosystem_central",
        f"SELECT COUNT(*) FROM knowledge_bridge WHERE target_agent='meghan-alpha' AND urgency='critical' AND message LIKE '%{check_name}%';")
    ok = rc == 0 and out.strip() == "1"
    all_ok &= check("knowledge_bridge escalation", ok, out)
    results["kb_escalation"] = out

    # 4. velocity_events stale — USE age(), NOT pattern matching!
    out, rc = run_psql("ecosystem_central",
        "SELECT stream, EXTRACT(EPOCH FROM age(NOW(), MAX(timestamp)))/86400 as days_stale FROM velocity_events GROUP BY stream;")
    ok = rc == 0 and len(out) > 0
    if ok and out:
        for line in out.split('\n'):
            if '|' in line:
                parts = line.split('|')
                if len(parts) == 2:
                    try:
                        if float(parts[1].strip()) <= 30:
                            ok = False
                            break
                    except ValueError:
                        ok = False
    all_ok &= check("velocity_events all streams >30d stale", ok, out)
    results["velocity_staleness"] = out

    # 5. pipeline_health cron stall
    out, rc = run_psql("ecosystem_central",
        f"SELECT COUNT(*) FROM pipeline_health WHERE check_time > NOW() - INTERVAL '{hours} hours';")
    ok = rc == 0 and out.strip() == "0"
    all_ok &= check(f"pipeline_health cron stall (0 entries last {hours}h)", ok, out)
    results["pipeline_stall"] = out

    # 6. A2A-OUTBOX.md
    outbox = os.path.expanduser("~/A2A-OUTBOX.md")
    ok = os.path.exists(outbox) and ("CRITICAL" in open(outbox).read() if os.path.exists(outbox) else False)
    all_ok &= check("A2A-OUTBOX.md escalation entry", ok, "exists" if os.path.exists(outbox) else "MISSING")
    results["a2a_outbox"] = "exists" if os.path.exists(outbox) else "MISSING"

    # 7. Vera enricher process
    ps_out = subprocess.run("ps aux | grep vera_enricher | grep -v grep 2>&1", shell=True, capture_output=True, text=True, timeout=10).stdout
    ok = "vera_enricher" in ps_out
    all_ok &= check("Vera enricher process running", ok, "yes" if ok else "no")
    results["vera"] = ok

    # 8. Thatsthem scrapers
    ps_out = subprocess.run("ps aux | grep thatsthem_scraper | grep -v grep 2>&1", shell=True, capture_output=True, text=True, timeout=10).stdout
    ok = "thatsthem_scraper.py" in ps_out
    all_ok &= check("Thatsthem scrapers running", ok, "yes" if ok else "no")
    results["thatsthem"] = ok

    print(f"\n{'=' * 60}")
    print(f"OVERALL: {'ALL PASS' if all_ok else 'FAILURES DETECTED'}")
    print(json.dumps(results, default=str))
    sys.exit(0 if all_ok else 1)

if __name__ == "__main__":
    main()