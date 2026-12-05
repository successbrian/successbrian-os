#!/usr/bin/env python3
"""Health Scout DB Insert — Dual-mode: HealthProfs (phone-only) + GitHub (email).
Usage: Edit the healthprofs[] and github_leads[] lists, then run.
Works in cron mode (execute_code blocked) — run via: python3 /path/to/this/script.py
"""
import subprocess

PG = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified", "-q", "-t", "-A"]

def pg(sql: str) -> str:
    """Run a query, return stripped output. Returns 'ERR:...' on error."""
    r = subprocess.run(PG + ["-c", sql], capture_output=True, text=True, timeout=10)
    if r.returncode != 0 and "ERROR" in (r.stderr or ""):
        return f"ERR:{r.stderr.strip()[:80]}"
    return (r.stdout or "").strip()

def person_exists(fn: str, ln: str) -> int | None:
    """Check if person already exists from health-scout source."""
    out = pg(f"SELECT id FROM people.people WHERE first_name='{fn}' AND last_name='{ln}' AND source='health-scout' LIMIT 1;")
    if out and out.isdigit():
        return int(out)
    return None

def insert_person(fn: str, ln: str, tags: str) -> int | None:
    """Insert person with explicit NEXTVAL, return new ID."""
    out = pg(f"INSERT INTO people.people (id, first_name, last_name, source, tags, status) VALUES (NEXTVAL('people.people_id_seq'), '{fn}', '{ln}', 'health-scout', ARRAY[{tags}], 'new') RETURNING id;")
    for line in out.split('\n'):
        line = line.strip()
        if line.isdigit():
            return int(line)
    return None

def insert_phone(pid: int, phone: str, notes: str):
    """Insert phone + update extra_data notes."""
    safe_notes = notes.replace("'", "''")
    pg(f"INSERT INTO people.phones (person_id, phone, source, phone_type) VALUES ({pid}, '{phone}', 'health-scout', 'work') ON CONFLICT DO NOTHING;")
    pg(f"UPDATE people.people SET extra_data = jsonb_set(COALESCE(extra_data,'{{}}'), '{{notes}}', '\"{safe_notes}\"') WHERE id={pid};")

def insert_email(pid: int, email: str):
    """Insert email."""
    pg(f"INSERT INTO people.emails (person_id, email, source) VALUES ({pid}, '{email}', 'health-scout') ON CONFLICT DO NOTHING;")

# ─── EDIT THESE LISTS ───
# Format: (first_name, last_name, phone_or_email, tags_sql, notes)
# Tags MUST be SQL-safe: 'tag1','tag2'  (with single quotes)
healthprofs = [
    # ("First", "Last", "(XXX) XXX-XXXX", "'health','diabetes'", "Credentials — specialty description"),
]

github_leads = [
    # ("First", "Last", "email@domain.com", "'health','glp-1'", "repo-name — description"),
]

# ─── INSERTION LOOP ───
results = {"inserted": [], "skipped": [], "failed": []}

for fn, ln, contact, tags, notes in healthprofs:
    pid = person_exists(fn, ln)
    if pid:
        results["skipped"].append(f"{fn} {ln} (id={pid})")
        print(f"  SKIP: {fn} {ln} (id={pid})")
    else:
        pid = insert_person(fn, ln, tags)
        if pid:
            results["inserted"].append(f"{fn} {ln} (id={pid})")
            print(f"  INSERTED: {fn} {ln} (id={pid}) — {tags}")
            insert_phone(pid, contact, notes)
        else:
            results["failed"].append(f"{fn} {ln}")
            print(f"  FAILED: {fn} {ln}")

for fn, ln, email, tags, repo in github_leads:
    pid = person_exists(fn, ln)
    if pid:
        results["skipped"].append(f"{fn} {ln} (id={pid})")
        print(f"  SKIP: {fn} {ln} (id={pid})")
    else:
        pid = insert_person(fn, ln, tags)
        if pid:
            results["inserted"].append(f"{fn} {ln} (id={pid})")
            print(f"  INSERTED: {fn} {ln} (id={pid}) — {tags}")
            insert_email(pid, email)
        else:
            results["failed"].append(f"{fn} {ln}")
            print(f"  FAILED: {fn} {ln}")

print(f"\nInserted: {len(results['inserted'])}, Skipped: {len(results['skipped'])}, Failed: {len(results['failed'])}")
