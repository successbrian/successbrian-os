#!/usr/bin/env python3
"""
Verify production_tracker.py people_total query reliability.

This script checks whether the people_unified.people count query
used by collect_oliabo_leads() is timing out or returning stale data.

Usage:
    python3 verify_people_total.py [--timeout 3]

Exit codes:
    0 - query completed within timeout and returned consistent results
    1 - query timed out or returned wildly different results
"""

import argparse
import time
import sys

import psycopg2


DB_DSN = "host=127.0.0.1 dbname=people_unified user=postgres password=sombalance"


def check_schema(conn):
    """Verify source column type and indexes."""
    cur = conn.cursor()
    cur.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'people'
          AND table_name = 'people'
          AND column_name = 'source'
    """)
    rows = cur.fetchall()
    print("[SCHEMA] source column:")
    for r in rows:
        print(f"  {r[0]}: {r[1]}")

    cur.execute("""
        SELECT indexname, indexdef
        FROM pg_indexes
        WHERE schemaname = 'people'
          AND tablename = 'people'
    """)
    rows = cur.fetchall()
    print("[INDEXES] on people.people:")
    for r in rows:
        print(f"  {r[0]}: {r[1]}")
    print()


def time_query(conn, timeout_s=3):
    """Time the LIKE '%search%' count query."""
    cur = conn.cursor()
    cur.execute("SET LOCAL statement_timeout = %s", (f"{timeout_s}s",))

    start = time.monotonic()
    try:
        cur.execute("SELECT count(*) FROM people.people WHERE source LIKE '%%search%%'")
        count = cur.fetchone()[0]
        elapsed = time.monotonic() - start
        print(f"[QUERY] count={count}  elapsed={elapsed:.2f}s  timeout={timeout_s}s")
        return count, elapsed, None
    except psycopg2.errors.QueryCanceled as e:
        elapsed = time.monotonic() - start
        print(f"[QUERY] TIMED OUT after {elapsed:.2f}s  (timeout={timeout_s}s)")
        return 0, elapsed, e
    except Exception as e:
        elapsed = time.monotonic() - start
        print(f"[QUERY] ERROR after {elapsed:.2f}s: {e}")
        return None, elapsed, e


def check_oscillation(conn):
    """Check recent production_hourly for leads_total wild swings."""
    cur = conn.cursor()
    cur.execute("""
        SELECT hour_bucket, metric_value
        FROM ecosystem_central.production_hourly
        WHERE pipeline_name = 'oliabo_leads'
          AND metric_name = 'leads_total'
          AND hour_bucket >= NOW() - INTERVAL '8 hours'
        ORDER BY hour_bucket DESC
    """)
    rows = cur.fetchall()
    if not rows:
        print("[OSCILLATION] no recent production_hourly rows found")
        return True

    values = [float(r[1]) for r in rows]
    print(f"[OSCILLATION] last {len(values)} leads_total readings:")
    for r in rows:
        print(f"  {r[0]}: {r[1]:,}")

    # Detect binary swing: max > 2x min within last 4 readings
    recent = values[:4]
    if len(recent) >= 2 and max(recent) > 2 * min(recent):
        swing = max(recent) - min(recent)
        print(f"[OSCILLATION] DETECTED: swing of {swing:,.0f} in last 4 hours")
        return False
    print("[OSCILLATION] values appear stable")
    return True


def main():
    parser = argparse.ArgumentParser(description="Verify people_total query reliability")
    parser.add_argument("--timeout", type=int, default=3, help="statement_timeout seconds (default: 3)")
    args = parser.parse_args()

    conn = psycopg2.connect(DB_DSN)
    try:
        check_schema(conn)
        count, elapsed, err = time_query(conn, timeout_s=args.timeout)
        ok = check_oscillation(conn)

        if err or not ok:
            print("\nRESULT: FAIL — people_total query is unreliable")
            sys.exit(1)
        if elapsed > args.timeout * 0.9:
            print(f"\nRESULT: WARN — query took {elapsed:.1f}s against {args.timeout}s timeout")
            sys.exit(1)
        print("\nRESULT: PASS — query reliable within timeout")
        sys.exit(0)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
