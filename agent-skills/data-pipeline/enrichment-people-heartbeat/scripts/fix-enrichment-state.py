#!/usr/bin/env python3
"""Fix enrichment_state constraint violations after Ollama occupation enrichment.

When occupation updates succeed but enrichment_state value violates
people_enrichment_state_check (valid: none/partial/full/msv_only/email_only),
run this CTE batch fix.

Usage: Update OCCUPY_MAP with {id: occupation} dict, then run via terminal():
  python3 scripts/fix-enrichment-state.py
"""
import subprocess, sys

DB = "people_unified"

# Update this map with your batch results
OCCUPY_MAP = {
    # 290631704: "Data Analyst",
    # 290631705: "Data Analyst",
    # ... add all records from your batch
}

def psql(query):
    cmd = f"psql -h /var/run/postgresql -U successbrian -d {DB} -t -A -c \"{query}\""
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
    return r.stdout.strip(), r.stderr.strip(), r.returncode

def esc(s):
    return s.replace("'", "''")

cases_parts = []
for rid, occ in OCCUPY_MAP.items():
    cases_parts.append(f"WHEN {rid} THEN '{esc(occ)}'")
cases = "\n      ".join(cases_parts)
ids = ", ".join(str(r) for r in OCCUPY_MAP.keys())

# Verify all are in valid enrichment_state before fixing
check_q = f"""
SELECT COUNT(*) FROM people.people
WHERE id IN ({ids})
  AND enrichment_state NOT IN ('none','partial','full','msv_only','email_only');
"""
out, _, _ = psql(check_q)
print(f"Records with INVALID enrichment_state: {out}")

# CTE batch fix
update_q = f"""
WITH updates AS (
  SELECT id,
    CASE id
      {cases}
    END AS new_occ
  FROM people.people
  WHERE id IN ({ids})
)
UPDATE people.people p
SET occupation = u.new_occ,
    last_processed_by = 'enrichment-people-heartbeat',
    enriched_at = now(),
    enrichment_state = 'partial'
FROM updates u
WHERE p.id = u.id AND u.new_occ IS NOT NULL;
"""
out, err, rc = psql(update_q)
if rc != 0:
    print(f"FAILED: {err}", file=sys.stderr)
    sys.exit(1)
print(f"Batch update: {out}")

# Verify
ids_short = ids[:200] + ("..." if len(ids) > 200 else "")
verify_q = f"""
SELECT COUNT(*) FILTER (WHERE occupation IS NOT NULL) AS filled,
       COUNT(*) FILTER (WHERE occupation IS NULL) AS still_null,
       COUNT(*) FILTER (WHERE enrichment_state = 'partial') AS partial_state
FROM people.people WHERE id IN ({ids_short});
"""
out, _, _ = psql(verify_q)
print(f"Verification: {out}")
