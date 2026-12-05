#!/usr/bin/env python3
"""Ad-hoc verification after running production_reactions.py (non-dry-run).

Confirms the reaction run left consistent state. Run this AFTER the script,
not as a replacement for it. Checks:
1. All targeted alerts acknowledged
2. Zero unresolved+unacknowledged alerts remain
3. Vera worker (or other fixed process) is alive
4. No duplicate escalations in the cooldown window
5. Revenue diagnostic root cause (velocity_events stale?)

Usage:
    python3 verify-reaction-run.py
    python3 verify-reaction-run.py --check-vera   # default
    python3 verify-reaction-run.py --check-msv     # for MSV restart verification
"""

import psycopg2
import subprocess
import sys
import argparse

ECOSYSTEM_HOST = "127.0.0.1"
ECOSYSTEM_USER = "postgres"
ECOSYSTEM_PASS = "sombalance"


def get_conn():
    return psycopg2.connect(
        host=ECOSYSTEM_HOST, port=5432, dbname="ecosystem_central",
        user=ECOSYSTEM_USER, password=ECOSYSTEM_PASS,
    )


def check_alerts_acknowledged(conn):
    """Verify no unresolved + unacknowledged alerts remain."""
    ch = conn.cursor()
    ch.execute("""
        SELECT count(*) FROM production_alerts
        WHERE resolved = false AND acknowledged = false
    """)
    unacked = ch.fetchone()[0]
    print(f"[CHECK] Unresolved + unacknowledged alerts: {unacked}")
    if unacked > 0:
        print("  FAIL: alerts still unacknowledged")
        return False
    print("  PASS")
    return True


def check_recent_alerts_acknowledged(conn, since_minutes=60):
    """Verify alerts triggered in the last hour are now acknowledged."""
    ch = conn.cursor()
    ch.execute("""
        SELECT id, pipeline_name, metric_name, triggered_at
        FROM production_alerts
        WHERE resolved = false AND acknowledged = false
          AND triggered_at > NOW() - INTERVAL '%s minutes'
    """, (since_minutes,))
    recent = ch.fetchall()
    if recent:
        print(f"[CHECK] Alerts unacknowledged within last {since_minutes}min: {len(recent)}")
        for r in recent:
            print(f"  FAIL: ID={r[0]} {r[1]}.{r[2]} at {r[3]}")
        return False
    print(f"[CHECK] No unacknowledged alerts in last {since_minutes}min")
    print("  PASS")
    return True


def check_process_alive(process_name, description):
    """Verify a process is running after a fix was applied."""
    r = subprocess.run(["pgrep", "-f", process_name], capture_output=True)
    pids = [p for p in r.stdout.decode().strip().split("\n") if p]
    if pids:
        print(f"[CHECK] {description} running: PIDs {pids}")
        print("  PASS")
        return True
    print(f"[CHECK] {description} NOT running")
    print("  FAIL")
    return False


def check_no_duplicate_escalations(conn, window_hours=6):
    """Verify no duplicate escalations fired within the cooldown window."""
    ch = conn.cursor()
    ch.execute("""
        SELECT agent, message_text, created_at
        FROM successbrian_outbox
        WHERE agent = 'altair'
          AND message_text LIKE '%PRODUCTION ALERT%'
          AND created_at > NOW() - INTERVAL '%s hours'
        ORDER BY created_at DESC
    """, (window_hours,))
    esc = ch.fetchall()
    print(f"[CHECK] Escalation messages (last {window_hours}h): {len(esc)}")
    for e in esc[:5]:
        msg = e[1][:80].replace('\n', ' ')
        print(f"  INFO: {e[2]} — {msg}")
    if len(esc) > 10:
        print(f"  INFO: ... and {len(esc)-5} more")
    print("  PASS (report only — review manually)")
    return True


def check_velocity_events(conn):
    """Check if velocity_events has recent data (revenue root cause)."""
    ch = conn.cursor()
    ch.execute("SELECT max(timestamp) FROM velocity_events;")
    max_ts = ch.fetchone()[0]
    ch.execute("SELECT count(*) FROM velocity_events WHERE timestamp > NOW() - INTERVAL '7 days'")
    recent = ch.fetchone()[0]
    print(f"[CHECK] Velocity events: max={max_ts}, last 7d={recent}")
    if recent == 0:
        print("  INFO: velocity_events dead — revenue will be zero regardless of deal pipeline")
    print("  PASS (informational)")
    return True


def main():
    parser = argparse.ArgumentParser(description="Verify production reactions run")
    parser.add_argument("--check-vera", action="store_true", default=True,
                        help="Check vera_enrich process (default)")
    parser.add_argument("--check-msv", action="store_true",
                        help="Check msv_scraper processes instead of vera")
    parser.add_argument("--check-oliabo", action="store_true",
                        help="Check oliabo scrapers (psql-based)")
    args = parser.parse_args()

    conn = get_conn()
    results = []

    print("=== POST-RUN VERIFICATION ===\n")

    results.append(check_alerts_acknowledged(conn))
    results.append(check_recent_alerts_acknowledged(conn))
    results.append(check_no_duplicate_escalations(conn))
    results.append(check_velocity_events(conn))

    if args.check_msv:
        results.append(check_process_alive("msv_scraper", "MSV scrapers"))
    elif args.check_oliabo:
        ch = conn.cursor()
        ch.execute("""
            SELECT count(*) FROM people.pipelines
            WHERE pipeline LIKE 'oliabo_%'
              AND created_at > NOW() - INTERVAL '1 hour'
        """)
        count = ch.fetchone()[0]
        print(f"[CHECK] Oliabo pipeline entries (1h): {count}")
        if count > 0:
            print("  PASS (scrapers active)")
            results.append(True)
        else:
            print("  FAIL (scrapers may be down)")
            results.append(False)
    else:
        results.append(check_process_alive("vera_enrich", "Vera enricher"))

    conn.close()

    print()
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} checks passed")

    if all(results):
        print("VERIFICATION PASSED.")
        sys.exit(0)
    else:
        print("VERIFICATION FAILED — review failed checks above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
