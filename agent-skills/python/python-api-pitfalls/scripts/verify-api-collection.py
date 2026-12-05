#!/usr/bin/env python3
"""Ad-hoc verification for API-driven data collection cycles."""
import subprocess, sys

DB = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified"]

def check(condition, msg):
    if condition:
        print(f"PASS  {msg}")
        return True
    print(f"FAIL  {msg}")
    return False

expected_ids = [290669250, 290669251, 290669252, 290669253, 290669254]
passed = True

for pid in expected_ids:
    r = subprocess.run(DB + ["-t", "-A", "-c",
        f"SELECT COUNT(*) FROM people.people WHERE id={pid} AND source='credit-scout';"],
        capture_output=True, text=True, timeout=10)
    if int(r.stdout.strip()) != 1:
        passed = False
        print(f"FAIL  Person {pid} not found")

r = subprocess.run(DB + ["-t", "-A", "-c",
    f"SELECT COUNT(*) FROM people.emails e JOIN people.people p ON e.person_id=p.id WHERE p.id IN {tuple(expected_ids)} AND e.source='credit-scout';"],
    capture_output=True, text=True, timeout=10)
if not check(int(r.stdout.strip()) == len(expected_ids),
             f"{len(expected_ids)} emails linked to {len(expected_ids)} people"):
    passed = False

r = subprocess.run(DB + ["-t", "-A", "-c",
    f"SELECT COUNT(*) FROM (SELECT email FROM people.emails WHERE person_id IN {tuple(expected_ids)} GROUP BY email HAVING COUNT(*) > 1) dups;"],
    capture_output=True, text=True, timeout=10)
if not check(int(r.stdout.strip()) == 0, "No duplicate emails among new inserts"):
    passed = False

sys.exit(0 if passed else 1)
