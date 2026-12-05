#!/usr/bin/env python3
"""Check for stale pending huddle requests outside the 48h agenda window.

Run after daily_cycle.py returns 0 targets. Surfaces requests that
determine_todays_huddle_targets() cannot see because they're older than
48h (huddle-management-system pitfall #19, huddle-daily-cycle "0 Targets != All Clear").

Usage: python3 check_stale_requests.py [--days N] [--priority HIGH]
"""
import psycopg2
import sys

DB_CONFIG = {
    "host": "/var/run/postgresql",
    "user": "successbrian",
    "dbname": "ecosystem_central",
}

def main():
    days = 30
    priority_filter = None
    args = sys.argv[1:]
    for i, arg in enumerate(args):
        if arg in ("--days", "-d") and i + 1 < len(args):
            days = int(args[i + 1])
        if arg in ("--priority", "-p") and i + 1 < len(args):
            priority_filter = args[i + 1]

    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    query = """
        SELECT id, source_agent, request_type, title, priority, status,
               target_vps, created_at, NOW() - created_at AS age
        FROM public.huddle_requests
        WHERE status = 'pending'
        AND created_at > NOW() - INTERVAL '%s days'
    """ % days
    if priority_filter:
        query += " AND priority = %s"
        cur.execute(query, (priority_filter,))
    else:
        cur.execute(query)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    if not rows:
        print(f"No pending requests in last {days} days.")
        return

    print(f"=== Pending Huddle Requests (last {days} days) ===")
    for r in rows:
        print(f"\n{r[0]}")
        print(f"  Priority: {r[4]}  |  Age: {r[8]}  |  Created: {r[7]}")
        print(f"  Target VPs: {r[6]}")
        print(f"  Title: {r[3]}")

if __name__ == "__main__":
    main()
