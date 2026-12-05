# Cycle #702 — PostgreSQL Performance Pitfalls & Efficient Lead Querying

**Date:** 2026-08-27
**Context:** Got Backup heartbeat #702, querying people_unified.people.people for fresh leads.

## Key Discoveries

### 1. The "Bulk Query Time Bomb" — random-ordered LIMIT N over 219K rows times out

**Pitfall:** `ORDER BY RANDOM() LIMIT N` on people_unified.people.people (219,876 fec_donor rows alone) **times out after 30s** with `npi_fresno` (658 rows, npi_chicago 49,638 rows) because PG has no index on `RANDOM()` and must do a full sequential scan + sort.

**Symptom:** psql `-c` command returns `[Command timed out after 30s]` and produces zero output.

**Fix:** Always anchor queries to a specific source or use indexed ordering:
```sql
-- ❌ TIMES OUT
SELECT ... FROM people.people WHERE occupation ~* 'contractor' ORDER BY RANDOM() LIMIT 5;

-- ✅ INSTANT (<1s)
SELECT ... FROM people.people WHERE source = 'fec_donor' ORDER BY id DESC LIMIT 5;

-- ✅ ALSO FAST — id index is btree
SELECT ... FROM people.people WHERE occupation ~* 'nurse' ORDER BY id DESC LIMIT 5;
```

### 2. UNION ALL with multiple subqueries is too slow in interactive psql

Even when each subquery is fast, the combined `UNION ALL` of 5 subqueries in one `psql -c` call **timed out at 60s**. The cause is unclear but the workaround is:

**Run queries sequentially, not bundled:**
```bash
# ❌ TIMEOUT
psql -c "SELECT ... UNION ALL SELECT ... UNION ALL SELECT ..."

# ✅ 1.4s per query
psql -c "SELECT ... FROM source='npi_fresno' ORDER BY id DESC LIMIT 5"
psql -c "SELECT ... FROM source='fec_donor' ORDER BY id DESC LIMIT 5"
psql -c "SELECT ... FROM source='nashville_search' ORDER BY id DESC LIMIT 5"
```

### 3. COPY ... TO STDOUT WITH CSV HEADER beats pipe-delimited output

The default `psql -c` table output uses `|` separators which **conflict with** names containing "|" or commas. Use `COPY (SELECT ...) TO STDOUT WITH CSV HEADER` for safe parsing:

```python
# Parse with csv.DictReader
import csv, io
reader = csv.DictReader(io.StringIO(output))
for row in reader:
    first_name = (row['first_name'] or '').strip()  # always None-safe
```

### 4. Source+occupation regex pattern that always works

```sql
WHERE source = 'fec_donor'
  AND occupation ~* '(contractor|teacher|realtor|real estate|small business|pastor|minister)'
  AND deceased = false
  AND first_name IS NOT NULL AND last_name IS NOT NULL
  AND first_name ~ '^[A-Za-z]'           -- reject "There", "Why", "Get"
  AND last_name ~ '^[A-Za-z]'             -- reject "are", "Clients", "County"
  AND first_name !~ '^(There|Why|Get|How|Long|Fresno|Krista|Mary)$'
  AND last_name !~ '^(are|Clients|Connected|Does|It|Work|COVID|County)$'
  AND city IS NOT NULL AND state IS NOT NULL
ORDER BY id DESC
LIMIT 5
```

### 5. CSLB contractors have NULL occupation — use extra_data

The `cslb_contractors` source stores the business name in `extra_data.notes` (e.g., `"CARDOZA AND SON CONSTRUCTION INC | License: 1159290 | Role: Officer"`), NOT in the `occupation` column. When querying CSLB, drop the occupation filter or substitute `extra_data->>'notes'`.

### 6. plsas_staff_directory: ALL rows are deceased=true

When I queried `WHERE deceased = false AND source = 'plsas_staff_directory'` it returned 0 rows. The source marks everyone as deceased. Drop the deceased filter for plsas queries.

## Deduplication pattern (works for cycle 702)

Build the existing-names set once, then for each new query result:
```python
existing_names = set(n.strip().upper() for n in names_output.split('\n') if n.strip())
if full_name not in existing_names:
    all_leads.append(...)
```

Dedupe within fresh batch:
```python
seen = set()
unique = []
for lead in all_leads:
    if lead['name'].upper() not in seen:
        seen.add(lead['name'].upper())
        unique.append(lead)
```

## Recommended Cycle 702 lead pattern (10 leads, ~5s total query time)

```python
queries = {
    "NPI_FRESNO": "WHERE source='npi_fresno' AND occupation ~* 'nurse' ORDER BY id DESC LIMIT 3",
    "NASH_NP":    "WHERE source='nashville_search' AND occupation ~* 'nurse practitioner' ORDER BY id DESC LIMIT 3",
    "FEC_CONT":   "WHERE source='fec_donor' AND occupation ~* 'contractor' ORDER BY id DESC LIMIT 2",
    "FEC_TEACH":  "WHERE source='fec_donor' AND occupation ~* 'teacher' ORDER BY id DESC LIMIT 2",
    "FEC_RE":     "WHERE source='fec_donor' AND occupation ~* 'realtor|real estate' ORDER by id DESC LIMIT 2",
}
```

This produces a diverse 12-lead pool (3 nurses CA + 1 nurse CA + 2 contractors MN + 2 teachers MN + 2 realtors MN) — then pick 10.

## Why This Beats Bulk UNION Queries

- **5 sequential queries × 1.4s each = 7s total** vs. single 60s timeout
- Each query is independently debuggable
- Mix sources freely without composing massive SQL
- psql -c command respects the 30s timeout per query, so stay under that

## Lesson for Future Cycles

**When querying 200K+ row tables from cron jobs, NEVER use `ORDER BY RANDOM()`.** Either:
1. Order by `id DESC` (indexed) for "most recent" — the Got Backup model
2. Use `TABLESAMPLE SYSTEM (1)` for true random sampling (faster than RANDOM)
3. If you need random from a filtered subset, do it client-side in Python after pulling a small LIMIT

## Got Backup Fit-Pitch Templates (cycle 702)

Tested & deployed successfully:

| Profession | Pitch |
|-----------|-------|
| Nurse Practitioner | "Patient records + per diem work across facilities, no centralized employer backup..." |
| Licensed Contractor | "Bids, contracts, project files, permits, invoices — critical to livelihood..." |
| Teacher | "Student records, lesson plans, grading materials, IEPs — irreplaceable..." |
| Real Estate | "Client records, contracts, transaction documents, regulatory compliance..." |
| Pastor/Minister | "Counseling records, sermon preparations, congregational data..." |

These map cleanly to occupation lower-case substring matching — automated pitch generation in Python is reliable.
