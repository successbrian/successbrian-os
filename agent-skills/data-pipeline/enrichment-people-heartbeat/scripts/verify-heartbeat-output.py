#!/usr/bin/env python3
"""Enrichment-People heartbeat post-run verification.

Checks that batch enrichment landed correctly in people.people.
Run after any heartbeat cycle that fills occupations via Ollama.

Usage: python3 scripts/verify-heartbeat-output.py
Requires: psql with successbrian@people_unified (PGPORT must be overridden)
"""
import subprocess
import os
os.environ['PGPORT'] = '5432'

# Update PERSON_IDS with the IDs from the current heartbeat batch
PERSON_IDS = []  # Populate from heartbeat run


def psql(args):
    cmd = ["psql", "-h", "/var/run/postgresql", "-p", "5432", "-U", "successbrian",
           "-d", "people_unified", "-t", "-A"] + args
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return r.stdout.strip(), r.returncode


def check_occupations_filled():
    if not PERSON_IDS:
        print("SKIP: No PERSON_IDS set — populate from heartbeat run")
        return True
    ids = ",".join(str(pid) for pid in PERSON_IDS)
    out, rc = psql(["-c", f"SELECT COUNT(*) FROM people.people WHERE id IN ({ids}) AND occupation IS NOT NULL AND occupation != '';"])
    count = int(out) if out.isdigit() else 0
    if count == len(PERSON_IDS):
        print(f"PASS: {count}/{len(PERSON_IDS)} occupations filled")
        return True
    else:
        print(f"FAIL: {count}/{len(PERSON_IDS)} occupations filled")
        return False


def check_enriched_at_set():
    if not PERSON_IDS:
        print("SKIP: No PERSON_IDS set")
        return True
    ids = ",".join(str(pid) for pid in PERSON_IDS)
    out, rc = psql(["-c", f"SELECT COUNT(*) FROM people.people WHERE id IN ({ids}) AND enriched_at IS NOT NULL;"])
    count = int(out) if out.isdigit() else 0
    if count == len(PERSON_IDS):
        print(f"PASS: {count}/{len(PERSON_IDS)} enriched_at set")
        return True
    else:
        print(f"FAIL: {count}/{len(PERSON_IDS)} enriched_at set")
        return False


def check_batch_loss():
    """Check for records that got updates but lost occupation (Batch Loss pitfall)."""
    out, rc = psql(["-c", "SELECT COUNT(*) FROM people.people WHERE last_processed_by='enrichment-people-heartbeat' AND occupation IS NULL AND enriched_at IS NOT NULL;"])
    count = int(out) if out.isdigit() else 0
    if count == 0:
        print("PASS: No batch loss detected")
        return True
    else:
        print(f"FAIL: {count} records with occupation=NULL but enriched_at set (batch loss)")
        return False


def check_last_processed_by():
    if not PERSON_IDS:
        print("SKIP: No PERSON_IDS set")
        return True
    ids = ",".join(str(pid) for pid in PERSON_IDS)
    out, rc = psql(["-c", f"SELECT COUNT(*) FROM people.people WHERE id IN ({ids}) AND last_processed_by = 'enrichment-people-heartbeat';"])
    count = int(out) if out.isdigit() else 0
    if count == len(PERSON_IDS):
        print(f"PASS: {count}/{len(PERSON_IDS)} last_processed_by set")
        return True
    else:
        print(f"FAIL: {count}/{len(PERSON_IDS)} last_processed_by set")
        return False


if __name__ == "__main__":
    results = [
        check_occupations_filled(),
        check_enriched_at_set(),
        check_batch_loss(),
        check_last_processed_by(),
    ]
    print(f"\n{'ALL PASS' if all(results) else 'SOME FAILED'}")
