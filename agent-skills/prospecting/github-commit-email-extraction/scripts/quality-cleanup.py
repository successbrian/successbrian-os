#!/usr/bin/env python3
"""Post-insert quality cleanup for ai-scout GitHub harvest.

Removes garbage records after bulk insert:
- Own-agent references
- Gov/edu domains (unless exceptional)
- Role accounts (dev@, admin@, info@, etc.)
- Name/email mismatches
- Suspicious email locals (numeric prefixes, reversed names, plus-addresses)

FK-safe deletion order: tasks -> emails -> people
"""
import psycopg2
import sys

# Garbage email patterns to remove
GARBAGE_EMAILS = [
    'hermes.agent.2026@gmail.com',
    'agent@openclaw.ai',
    'dev@stock-sdk.linkdiary.cn',
    'colonist.one@thecolony.cc',
    'nicolasfinet@mac.home',
    'cafferychen777@tamu.edu',
    'claudio.filho@dataprev.gov.br',
    'npt.dc@outlook.com',
    'yubing744@gmail.com',
    'mjxnarco@pku.edu.cn',
    'nigelrmarkey+github@gmail.com',
    'georgeb@yelp.com',
    'monocongo@gmail.com',
    'odonnellquinn34@gmail.com',
    'sachiny09@gmail.com',
    'opshsy@gmail.com',
    'verossim.tv@gmail.com',
    'eu@jonatassoares.com',
    'reye20@gmail.com',
    'gkatz@indeed.com',
    # Add more as discovered
]

# Additional patterns that indicate garbage (regex)
GARBAGE_PATTERNS = [
    r'^.*@.*\.gov\.br$',       # Brazilian gov
    r'^.*@.*\.edu$',            # Education
    r'^.*@.*\.lan$',            # Local network
    r'^.*@.*\.home$',           # Local network
    r'^.*@.*\.local$',          # Local network
    r'^.*@.*\.example\.com$',   # Test
]

def main():
    conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", database="people_unified")
    conn.autocommit = False
    cur = conn.cursor()

    # Step 1: Find person IDs with garbage emails
    cur.execute("SELECT person_id, email FROM people.emails WHERE email = ANY(%s)", (GARBAGE_EMAILS,))
    garbage_records = cur.fetchall()
    print(f"Found {len(garbage_records)} garbage email records")

    # Step 2: Also find emails matching garbage patterns
    pattern_conditions = " OR ".join(["email ~* %s" for _ in GARBAGE_PATTERNS])
    cur.execute(f"SELECT person_id, email FROM people.emails WHERE {pattern_conditions}", GARBAGE_PATTERNS)
    pattern_records = cur.fetchall()
    print(f"Found {len(pattern_records)} pattern-matching garbage records")

    all_garbage = garbage_records + pattern_records
    garbage_person_ids = {r[0] for r in all_garbage}

    # Step 3: Delete in FK-safe order
    # 1. Delete tasks references
    for pid in garbage_person_ids:
        cur.execute("DELETE FROM people.tasks WHERE person_id = %s", (pid,))

    # 2. Delete emails
    for pid, email in all_garbage:
        cur.execute("DELETE FROM people.emails WHERE person_id = %s AND email = %s", (pid, email))

    # 3. Delete people with no remaining emails
    for pid in garbage_person_ids:
        cur.execute("SELECT COUNT(*) FROM people.emails WHERE person_id = %s", (pid,))
        if cur.fetchone()[0] == 0:
            cur.execute("DELETE FROM people.people WHERE id = %s", (pid,))
            print(f"Deleted person_id={pid} (no remaining emails)")

    conn.commit()
    print(f"\nCleanup complete. Removed {len(all_garbage)} garbage records.")
    cur.close()
    conn.close()

if __name__ == "__main__":
    main()