#!/usr/bin/env python3
"""Probe marketplace_listings.deal_tier for fragmentation + auto-drop rule holes.

Re-runnable verification for the tier taxonomy. Run after any tier migration to
confirm the enum is clean, or before writing any deal_tier-filtering query.

Usage: python3 check_tier_taxonomy.py
Connects via local socket (same pattern as daily_sweep.py).
"""
import subprocess, os

PGPASS = "GOMTIsgyJ95Nr2C@mqm2fGl9"


def pg(sql):
    env = os.environ.copy()
    env["PGPASSWORD"] = PGPASS
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
         "-d", "ecosystem_central", "-A", "-t", "-F", "|", "-c", sql],
        capture_output=True, text=True, env=env,
    )
    if r.returncode != 0:
        return "ERROR: " + r.stderr.strip()
    return r.stdout.strip()


def main():
    tiers = pg(
        "SELECT deal_tier, COUNT(*) FROM marketplace_listings "
        "GROUP BY deal_tier ORDER BY 2 DESC;"
    )
    print("=== distinct deal_tier values (fragmentation check) ===")
    for line in tiers.splitlines():
        if "|" in line:
            print("  " + line)
    print(f"\n(distinct values: {len([l for l in tiers.splitlines() if '|' in l])})")

    below = pg(
        "SELECT id, LEFT(title,40), discount_pct, deal_tier "
        "FROM marketplace_listings "
        "WHERE status='active' AND discount_pct < 10 "
        "ORDER BY discount_pct ASC;"
    )
    print("\n=== active listings below 10% (incl. negatives — auto-drop candidates) ===")
    print(below if below else "  (none)")


if __name__ == "__main__":
    main()
