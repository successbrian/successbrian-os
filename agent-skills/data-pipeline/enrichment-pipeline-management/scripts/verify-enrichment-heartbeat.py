#!/usr/bin/env python3
"""Verify enrichment-people heartbeat DB writes. Run after each heartbeat cycle."""
import psycopg2, sys

DB_ALTAIR = {"host": "127.0.0.1", "port": 5432, "dbname": "altair",
              "user": "successbrian", "password": "Succe55Brian!2026"}
DB_PEOPLE = {"host": "127.0.0.1", "port": 5432, "dbname": "people_unified",
              "user": "successbrian", "password": "Succe55Brian!2026"}

def check(label, condition, detail=""):
    if condition:
        print(f"  PASS: {label}")
        return True
    else:
        print(f"  FAIL: {label} — {detail}")
        return False

def main():
    errors = []
    passed = 0

    # 1. Verify second_brain entry in altair DB
    conn = psycopg2.connect(**DB_ALTAIR)
    cur = conn.cursor()
    cur.execute("SELECT topic FROM public.second_brain WHERE topic LIKE %s ORDER BY confirmed_at DESC LIMIT 1", ('enrichment-people-%',))
    if check("second_brain has enrichment entry", cur.fetchone() is not None):
        passed += 1
    else:
        errors.append("second_brain missing")

    # 2. Verify knowledge_bridge has enrichment entries
    cur.execute("SELECT COUNT(*) FROM public.knowledge_bridge WHERE source='enrichment-people' AND created_at >= NOW() - interval '2 hour'")
    count = cur.fetchone()[0]
    if check("knowledge_bridge has entries", count >= 2, f"only {count}"):
        passed += 1
    else:
        errors.append("kb entries insufficient")

    conn.close()

    # 3. Verify occupation labels in people_unified
    conn2 = psycopg2.connect(**DB_PEOPLE)
    cur2 = conn2.cursor()
    cur2.execute("SELECT COUNT(*) FROM people.people WHERE occupation IS NOT NULL AND enriched_at >= NOW() - interval '2 hour'")
    count = cur2.fetchone()[0]
    if check("occupation labels written", count >= 1, f"only {count}"):
        passed += 1
    else:
        errors.append("no occupation labels")

    conn2.close()

    print(f"\n{'='*40}")
    print(f"Verification: {passed}/{passed+len(errors)} passed")
    if errors:
        print("FAILURES:", errors)
        sys.exit(1)
    else:
        print("ALL PASSED")
        sys.exit(0)

if __name__ == "__main__":
    main()
