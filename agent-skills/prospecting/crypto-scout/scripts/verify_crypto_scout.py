#!/usr/bin/env python3
"""Verify crypto-scout session inserts — run after each cycle."""
import psycopg2, sys, json

DB = dict(host='localhost', port=5432, dbname='people_unified', user='successbrian')
conn = psycopg2.connect(**DB)
cur = conn.cursor()

# Check crypto-scout totals
cur.execute("SELECT COUNT(*) FROM people.people WHERE source='crypto-scout'")
total_people = cur.fetchone()[0]
cur.execute("SELECT COUNT(*) FROM people.emails WHERE source='crypto-scout'")
total_emails = cur.fetchone()[0]

print(f"crypto-scout: {total_people} people, {total_emails} emails")

# Check for orphaned emails (no matching person)
cur.execute("""
    SELECT e.email FROM people.emails e
    LEFT JOIN people.people p ON e.person_id = p.id
    WHERE e.source='crypto-scout' AND p.id IS NULL
""")
orphaned = cur.fetchall()
if orphaned:
    print(f"WARNING: {len(orphaned)} orphaned emails: {[r[0] for r in orphaned]}")
else:
    print("OK: No orphaned emails")

# Check for duplicate emails
cur.execute("""
    SELECT email, COUNT(*) FROM people.emails
    WHERE source='crypto-scout'
    GROUP BY email HAVING COUNT(*) > 1
""")
dupes = cur.fetchall()
if dupes:
    print(f"WARNING: {len(dupes)} duplicate emails: {dupes}")
else:
    print("OK: No duplicate emails")

# Check for noreply/github emails (should be filtered)
cur.execute("""
    SELECT email FROM people.emails
    WHERE source='crypto-scout'
    AND (lower(email) LIKE '%noreply%' OR lower(email) LIKE '%github%' OR lower(email) LIKE '%users.noreply%')
""")
junk = cur.fetchall()
if junk:
    print(f"WARNING: {len(junk)} junk emails (noreply/github): {junk}")
else:
    print("OK: No noreply/github emails")

conn.close()

if orphaned or dupes or junk:
    sys.exit(1)
print("All checks passed.")
