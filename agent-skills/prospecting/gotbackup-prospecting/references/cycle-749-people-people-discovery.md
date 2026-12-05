# Cycle #749 — people.people Table Discovery + New Virgin Sources

## Key Discovery
The `people.people` table **exists** and is the primary table for Got Backup prospecting.
- Fully qualified: schema `people`, table `people` → `people.people`
- Access via Unix socket: `psql -h /var/run/postgresql -U successbrian -d people_unified`
- Access via localhost: `psql -h localhost -U postgres -d people_unified`
- Schema: `id`, `first_name`, `last_name`, `occupation`, `city`, `state`, `primary_email`, `source`, `sources`, `created_date`, `lead_score`, `enriched_at`, etc.

## Bug in Previous Skill (Cycle #739)
Skill incorrectly stated `people.people` "does not exist" — wrong. Correct pattern always was `people.people` via psql.

## Execution Code Pattern for Fast DB Probes
When terminal psql times out (30s+ for COUNT GROUP BY), use `execute_code` with Python subprocess for faster 1-2 second probes:

```python
import subprocess
PG = ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-F", "|"]
r = subprocess.run(PG + ["-c", "SELECT COUNT(*) FROM people.people WHERE source = 'fastexpert_realtor';"], capture_output=True, text=True, timeout=5)
print(r.stdout)  # returns e.g. "669|"
```

## New Virgin Sources Added Cycle #749

### fastexpert_realtor — Real Estate Agents (669 available)
- Markets: Franklin TN, Antioch TN, Chicago IL, Lebanon TN, Nashville TN, Hendersonville TN, Murfreesboro TN
- Occupations: "Real Estate Agent", "Realtor"
- Email quality: mix of professional domains and webmail
- Fit: Real estate agents handle contracts, listings, closing docs — high business continuity need

### lslbc_la_contractors — Licensed Contractors (3,788 available)
- Markets: Houston TX, Baton Rouge LA, New Orleans LA, White Castle LA, Norco LA, Boyce LA
- Note: occupation column often empty for this source
- Fit: Licensed contractors handle bids, permits, invoices, project files

### church_staff — Church Staff (34 available)
- Contains: Staff (28), Associate Pastor (1), Executive Director (1), Music Intern (1), Prayer Ministry (1), Preschool Director (1), Senior Pastor (1)
- Use occupation filter for pastors

## Source Discovery Method
Systematic probe using Python subprocess with 5-second timeout:
```python
test_sources = ["fastexpert_realtor", "lslbc_la_contractors", "church_staff", ...]
for src in test_sources:
    r = subprocess.run(PG + ["-c", f"SELECT COUNT(*) FROM people.people WHERE source = '{src}' LIMIT 1;"], capture_output=True, text=True, timeout=5)
    try: cnt = int(r.stdout.strip().split("|")[0])
    except: pass
```

## Deployed Sources (Cycle #749)
Already in leads-found.md: atlanta_church_staff (8), atlanta_search (3), cslb_contractors (16), fresno_search (23), npi_atlanta (3), npi_chicago (3), npi_fresno_metro (20), npi_nashville_Physician (10), plsas_staff_directory (6) — 92 total before cycle 749.
