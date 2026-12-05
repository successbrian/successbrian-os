#!/usr/bin/env python3
"""Huddle cross-check: verify scan/agenda 'clean' results are not masking stale data.

When huddle_management.py scan returns 0 upgrade potentials AND agenda returns
empty, run this script before declaring the ecosystem healthy.

Usage: python3 huddle_cross_check.py [--critical-only]

Requires: psycopg2, access to ecosystem_central database.
"""
import argparse
import json
import urllib.request

import psycopg2
from datetime import datetime

DB_CONFIG = {"host": "localhost", "user": "successbrian", "database": "ecosystem_central"}


def main():
    parser = argparse.ArgumentParser(description="Cross-check huddle requests behind clean scan/agenda")
    parser.add_argument("--critical-only", action="store_true", help="Show only HIGH/critical pending")
    args = parser.parse_args()

    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    now = datetime.now()

    cur.execute("""
        SELECT id, source_agent, request_type, title, priority, status, created_at, target_vps
        FROM public.huddle_requests
        WHERE status = 'pending'
        ORDER BY created_at ASC
    """)
    pending = cur.fetchall()

    if not pending:
        print("PASS: No pending huddle requests.")
        cur.close()
        conn.close()
        return

    print(f"WARNING: {len(pending)} PENDING huddle request(s) found:")
    print("-" * 80)
    for row in pending:
        rid, source, rtype, title, priority, status, created, targets = row
        age_hours = (now - created).total_seconds() / 3600
        age_str = f"{age_hours:.0f}h" if age_hours < 24 else f"{age_hours/24:.1f}d"
        flag = " CRITICAL" if priority in ("high", "critical") and age_hours > 48 else ""
        if args.critical_only and priority not in ("high", "critical"):
            continue
        print(f"  [{priority.upper()}{flag}] {title}")
        print(f"    ID: {rid} | Source: {source} | Age: {age_str} | Created: {created}")
        print(f"    Targets: {targets}")
        print()

    cur.execute("""
        SELECT id, title, priority, created_at
        FROM public.huddle_requests
        WHERE status = 'pending'
        AND created_at < NOW() - INTERVAL '48 hours'
        ORDER BY created_at ASC
    """)
    stale = cur.fetchall()
    if stale:
        print(f"\nBLIND: {len(stale)} request(s) older than 48h (INVISIBLE to agenda):")
        for rid, title, priority, created in stale:
            print(f"  [{priority.upper()}] {title} (since {created})")

    try:
        req = urllib.request.Request(
            "http://127.0.0.1:18087/",
            data=json.dumps({"jsonrpc": "2.0", "method": "agents/list", "id": 1}).encode(),
            headers={"Content-Type": "application/json"},
        )
        resp = urllib.request.urlopen(req, timeout=5)
        agents = json.loads(resp.read()).get("result", {}).get("agents", {})
        if not agents:
            print("\n*** CRITICAL: A2A hub returns ZERO agents ***")
            print("    This is infrastructure-critical. Escalate immediately.")
        else:
            print(f"\nA2A hub: {len(agents)} agents registered")
    except Exception as e:
        print(f"\nA2A hub check: UNABLE TO CONNECT ({e})")

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()
