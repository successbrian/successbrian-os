# DB Query Optimization for people_unified (205M rows)

Last updated: 2026-08-11 — Cycle #343

## Critical Column Names

The `people.people` table uses `city` and `state` — NOT `location_city` or `location_state`:

```sql
-- WRONG (will error: column does not exist)
SELECT location_city, location_state FROM people.people;

-- CORRECT
SELECT city, state FROM people.people;
```

Full schema: `id, first_name, last_name, source, sources, city, state, country, whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result, searxng_date, searxng_result, tags, deceased, birthdate, extra_data, created_date, last_contact, mlm_companies, status, occupation, smoker, diabetic, weightloss, pain, interests, last_processed_by, enriched_at, relationship_to_deceased`

## Query Optimization Rules

### 1. NEVER run aggregate COUNT on people.people

The table has 205M+ rows. Full-table COUNT with FILTER clauses WILL time out (even with 15s+ timeout):

```sql
-- TIMEOUT: 205M rows, full scan
SELECT COUNT(*) FILTER (WHERE occupation ILIKE '%real estate%') FROM people.people;
```

**Workaround:** Use `LIMIT` + count results in Python, or query by source.

### 2. Use source-filtering for fast queries

Filtering by `source` column (which has fewer distinct values) is dramatically faster than occupation-only scans:

```sql
-- FAST: source-based filtering
SELECT first_name, last_name, occupation, primary_email, city, state, source
FROM people.people 
WHERE source IN ('oliabo_edina_recruiter', 'rightfit_directory', 'six_state_hourly')
  AND primary_email IS NOT NULL 
  AND primary_email ~ '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
ORDER BY id DESC LIMIT 30;
```

### 3. Narrow scan range with id offset

When the table is too large, restrict to recent rows:

```sql
-- Only scan last 500K rows
SELECT ... FROM people.people 
WHERE id > (SELECT MAX(id) - 500000 FROM people.people)
  AND occupation ILIKE '%yoga%'
ORDER BY id DESC LIMIT 20;
```

### 4. Use email regex as a filter, not just validation

The email regex pattern `'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'` filters out phone-number-as-email entries (common in NPI-sourced and nashville_search leads). Always include it.

### 5. Run queries individually in the terminal

For long-running queries, use `terminal(command=..., timeout=60)` individually rather than batching in `execute_code`. This avoids the 15s sandbox timeout killing slow queries.

## Effective Query Patterns

### By occupation + source (RECOMMENDED)

```sql
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -F '|' -c "
SELECT first_name, last_name, occupation, primary_email, city, state, source
FROM people.people 
WHERE occupation ILIKE '%chiropractor%'
  AND source IN ('oliabo_edina_recruiter', 'oliabo_edina_scout', 'six_state_hourly', 'web_search_direct')
  AND primary_email IS NOT NULL AND primary_email != ''
  AND primary_email ~ '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
ORDER BY id DESC LIMIT 20;
"
```

### Cross-reference check (Python)

```python
import subprocess
names_to_check = ["Name One", "Name Two"]
for name in names_to_check:
    r = subprocess.run(
        ["grep", "-c", name, "/home/successbrian/gotbackup-agent-output/leads-found.md"],
        capture_output=True, text=True, timeout=5
    )
    count = r.stdout.strip()
    if count == "0":
        print(f"FRESH: {name}")
```

### Detect deployed vs pipeline-note mentions

A `grep -c` count > 0 doesn't guarantee deployment. Check if the line is a table row (starts with `| #### |`) or just a pipeline note:

```python
r = subprocess.run(["grep", "-n", name, leads_file], capture_output=True, text=True)
for line in r.stdout.strip().split('\n'):
    if '|' in line and any(line.strip().startswith(str(n)) for n in range(1000, 4000)):
        print(f"DEPLOYED: {line}")
    else:
        print(f"NOTE: {line}")
```
