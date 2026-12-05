#!/usr/bin/env python3
"""Health Scout DB Insert — GitHub commit-email leads harvested 2026-08-26.
Real people building tools around blood sugar / GLP-1 / Ozempic / diabetes /
CGM / diabetic retinopathy (from recently-pushed GitHub repos with public
commit emails). Deduplicated by email against people.emails.
Run: python3 health-scout-insert-2026-08-26.py
"""
import subprocess

PG = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified", "-q", "-t", "-A"]

def pg(sql):
    r = subprocess.run(PG + ["-c", sql], capture_output=True, text=True, timeout=10)
    if r.returncode != 0 and "ERROR" in (r.stderr or ""):
        return f"ERR:{r.stderr.strip()[:120]}"
    return (r.stdout or "").strip()

def email_exists(email):
    out = pg(f"SELECT 1 FROM people.emails WHERE lower(email)=lower('{email.lower()}');")
    return bool(out)

def person_exists(fn, ln):
    out = pg(f"SELECT id FROM people.people WHERE first_name='{fn}' AND last_name='{ln}' AND source='health-scout' LIMIT 1;")
    if out and out.isdigit():
        return int(out)
    return None

def insert_person(fn, ln, tags):
    out = pg(f"INSERT INTO people.people (id, first_name, last_name, source, tags, status, weightloss) "
             f"VALUES (NEXTVAL('people.people_id_seq'), {pg_quote(fn)}, {pg_quote(ln)}, 'health-scout', ARRAY[{tags}], 'new', true) RETURNING id;")
    for line in out.split('\n'):
        line = line.strip()
        if line.isdigit():
            return int(line)
    return None

def insert_email(pid, email, notes):
    n = pg_quote(notes)
    pg(f"INSERT INTO people.emails (person_id, email, source, validation_note) "
       f"VALUES ({pid}, '{email.lower()}', 'health-scout', {n}) ON CONFLICT DO NOTHING;")

def pg_quote(s):
    """Safe-ish quoting for simple tokens (no embedded quotes in our data)."""
    return "'" + s.replace("'", "''") + "'"

# (first, last, email, tags_sql, notes)
LEADS = [
    ("Isabel", "Lusakueno", "isabelajuntos@gmail.com", "'health','diabetes','glp-1'", "Lusnick/diabetes-risk-prevention-dashboard — diabetes dashboard contributor"),
    ("Rohit", "Kumar", "yadavrohit8472@gmail.com", "'health','diabetes','glp-1'", "rohitkumarr11/Health-Project — diabetes dashboard contributor"),
    ("Suraj", "Giri", "sg922603@gmail.com", "'health','diabetes','glp-1'", "rohitkumarr11/Health-Project — diabetes dashboard contributor"),
    ("Faisal", "Guleed", "Gulfai1972@gmail.com", "'health','diabetes'", "Guleed2509/Hospital-readmission-model — hospital readmission ML (diabetes)"),
    ("Troy", "Young", "troy@troyyoung.com", "'health','diabetes','cgm'", "troyy0206/sugar — blood-sugar/GCM tracker"),
    ("Alex", "Ou", "oualex0312@gmail.com", "'health','diabetes','cgm'", "alexou8/DiaLog — diabetes logging app"),
    ("Alireza", "Chegeni", "Ahmadrezanourozii@gmail.com", "'health','diabetic-retinopathy','ai'", "Ahmadrezanourozii/Automatic-detection-of-diabetic-retinopathy — CNN diabetic retinopathy detection"),
    ("Kuldeep", "Sharma", "kuldeep987bs@gmail.com", "'health','diabetic-retinopathy','ai'", "Kuldeep987-BS/EYE-CARE-ASSISST — diabetic eye-care assist"),
]

inserted = []
skipped_dupe_email = []
failed = []

for fn, ln, email, tags, notes in LEADS:
    if email_exists(email):
        skipped_dupe_email.append(f"{fn} {ln} | {email}")
        print(f"  SKIP(email-dup): {fn} {ln} | {email}")
        continue
    pid = person_exists(fn, ln)
    if not pid:
        pid = insert_person(fn, ln, tags)
    if not pid:
        failed.append(f"{fn} {ln} | {email}")
        print(f"  FAILED: {fn} {ln} | {email}")
        continue
    insert_email(pid, email, notes)
    inserted.append(f"{fn} {ln} | id={pid} | {email}")
    print(f"  INSERTED: {fn} {ln} | id={pid} | {email}")

print(f"\nSummary: inserted={len(inserted)}, skipped_dupe_email={len(skipped_dupe_email)}, failed={len(failed)}")
print("Inserted:", inserted)
