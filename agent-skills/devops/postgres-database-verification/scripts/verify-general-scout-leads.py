#!/usr/bin/env python3
"""Ad-hoc verification for General Scout lead gen sessions.

Checks podcast script syntax, DB network auth, table schema, trigger guards,
new lead presence, lead identity, business-name guard, role-email guard, and
dedup guard. Edit EXPECTED_LEADS before running.

Usage: python3 scripts/verify-general-scout-leads.py
"""
import os
import psycopg2
import subprocess
import sys

EXPECTED_LEADS = {
    "tuckerwayne100@gmail.com": "Wayne Tucker",
    "coach4christianlife@yahoo.com": "Stephanie Griffin",
}

def check(condition, msg):
    status = "PASS" if condition else "FAIL"
    print(f"  [{status}] {msg}")
    if not condition:
        sys.exit(1)

print("=== General Scout Session Verification ===\n")

print("1. Podcast script syntax:")
result = subprocess.run(["python3", "-m", "py_compile", "/home/successbrian/scripts/general_scout_podcast_scrape_0821.py"], capture_output=True)
check(result.returncode == 0, f"general_scout_podcast_scrape_0821.py compiles (rc={result.returncode})")

print("\n2. DB connection (network auth):")
conn = psycopg2.connect(host="100.118.53.47", port=5432, user="memory_writer", password=os.environ.get("PGPASSWORD"), dbname="ecosystem_central", connect_timeout=10)
check(conn is not None, "Connected to ecosystem_central via network")
cur = conn.cursor()

print("\n3. Table schema:")
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='lead_scraper' AND table_name='oliabo_leads' ORDER BY ordinal_position")
cols = [r[0] for r in cur.fetchall()]
for c in ['full_name', 'email', 'source', 'source_url', 'created_at']:
    check(c in cols, f"Column {c} exists")

print("\n4. Trigger guard:")
cur.execute("SELECT trigger_name FROM information_schema.triggers WHERE event_object_table = 'oliabo_leads' AND event_object_schema = 'lead_scraper' AND event_manipulation = 'INSERT'")
triggers = [r[0] for r in cur.fetchall()]
check(len(triggers) >= 1, f"INSERT trigger active: {triggers}")

print("\n5. New leads from this session:")
cur.execute("SELECT full_name, email, source, created_at FROM lead_scraper.oliabo_leads WHERE created_at >= '2026-09-15 22:00:00' AND source LIKE 'general-scout%' ORDER BY created_at DESC")
leads = cur.fetchall()
check(len(leads) >= 2, f"At least 2 general-scout leads since session start (found {len(leads)})")
for name, email, source, created in leads:
    print(f"    {name} <{email}> [{source}]")

print("\n6. Lead verification:")
for email, expected_name in EXPECTED_LEADS.items():
    cur.execute("SELECT full_name FROM lead_scraper.oliabo_leads WHERE email = %s", (email,))
    row = cur.fetchone()
    check(row is not None, f"Lead exists: {email}")
    if row:
        check(row[0] == expected_name, f"Name match: {row[0]} == {expected_name}")

print("\n7. Business-name guard (24h):")
cur.execute("SELECT count(*) FROM lead_scraper.oliabo_leads WHERE source LIKE 'general-scout%' AND created_at >= now() - interval '24 hours' AND full_name ~* '\\b(?:LLC|INC|CORP|CORPORATION|LTD|LLP|COMPANY|CO\\b|P\\.?C\\.?|PLLC|PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|SERVICES|SOLUTIONS|CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|MANAGEMENT|AGENCY|VENTURES)\\b'")
check(cur.fetchone()[0] == 0, "No business-name leaks in 24h")

print("\n8. Role-email guard (24h):")
cur.execute("SELECT count(*) FROM lead_scraper.oliabo_leads WHERE source LIKE 'general-scout%' AND created_at >= now() - interval '24 hours' AND email ~* '(^|@)(info|admin|support|contact|sales|noreply|team|office|webmaster|podcast|media|marketing)(\\.|@|$)'")
check(cur.fetchone()[0] == 0, "No role-email leaks in 24h")

print("\n9. Dedup guard:")
cur.execute("SELECT count(*) - count(DISTINCT (full_name, email)) FROM lead_scraper.oliabo_leads WHERE source LIKE 'general-scout%' AND created_at >= now() - interval '24 hours'")
check(cur.fetchone()[0] == 0, "No (full_name,email) duplicates in 24h")

cur.close()
conn.close()
print("\n=== ALL VERIFICATIONS PASSED ===")
