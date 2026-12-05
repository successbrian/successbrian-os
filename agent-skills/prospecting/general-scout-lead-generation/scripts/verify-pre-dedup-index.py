#!/usr/bin/env python3
"""
Verify that the licensing board script's pre-dedup email index is complete.
Run BEFORE running general_scout_licensing_combined.py to avoid the
"leads pass script dedup but rejected by DB NOT EXISTS" gap.

Usage: python3 scripts/verify-pre-dedup-index.py
Uses TCP auth (host=100.118.53.47, memory_writer/Writer2026X).

Output:
  - DB unique email count (authoritative)
  - Script pre-dedup count (what the script would load)
  - Gap and percentage
  - PASS/FAIL recommendation
"""
import psycopg2
import sys

DB = {"host": "100.118.53.47", "port": 5432, "dbname": "ecosystem_central",
      "user": "memory_writer", "password": "Writer2026X", "connect_timeout": 15}

def main():
    conn = psycopg2.connect(**DB)
    cur = conn.cursor()

    # Authoritative count
    cur.execute("SELECT count(DISTINCT email) FROM lead_scraper.oliabo_leads WHERE email IS NOT NULL AND email != ''")
    db_count = cur.fetchone()[0]

    # Simulate the script's pre-dedup load
    cur.execute("SELECT count(*) FROM (SELECT DISTINCT lower(email) as email FROM lead_scraper.oliabo_leads WHERE email IS NOT NULL AND email != '') s")
    script_count = cur.fetchone()[0]

    # Total rows
    cur.execute("SELECT count(*) FROM lead_scraper.oliabo_leads")
    total_rows = cur.fetchone()[0]

    gap = db_count - script_count
    gap_pct = (gap / db_count * 100) if db_count > 0 else 0

    print(f"=== Pre-Dedup Index Verification ===")
    print(f"DB unique emails (authoritative):  {db_count:,}")
    print(f"Script would load (DISTINCT lower): {script_count:,}")
    print(f"Gap:                                {gap:,} ({gap_pct:.2f}%)")
    print(f"Total rows in table:               {total_rows:,}")

    if gap_pct > 0.5:
        print(f"RESULT: FAIL — gap > 0.5%, pre-dedup index INCOMPLETE")
        print(f"  -> Skip script-level pre-dedup, let DB NOT EXISTS guards handle dedup")
        print(f"  -> Expected: 'N leads to insert' but 0 DB inserts (all cross-join rejections)")
    elif gap_pct > 0:
        print(f"RESULT: WARN — small gap, pre-dedup mostly complete")
    else:
        print(f"RESULT: PASS — pre-dedup index matches DB")

    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
