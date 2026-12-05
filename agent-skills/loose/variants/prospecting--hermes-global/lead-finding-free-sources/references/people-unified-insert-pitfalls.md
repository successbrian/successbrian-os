# people_unified INSERT Pitfalls (Jul 19, 2026)

When inserting leads into people_unified.people from NPI discovery scripts, avoid these schema pitfalls. This applies to all Fresno metro scout cycles running under `oliabo-fresno` on the A2A hub.

## Pitfall #23: `notes` column does NOT exist in `people.people`

```sql
-- ERROR: column "notes" of relation "people" does not exist
INSERT INTO people.people (first_name, last_name, source, city, state, lead_score, occupation, status, notes) 
VALUES ('John', 'Smith', 'fresno_npi', 'Fresno', 'CA', 40, 'nutritionist', 'suspect', 'NPI provider');

-- CORRECT - remove notes column entirely
INSERT INTO people.people (first_name, last_name, source, city, state, lead_score, occupation, status) 
VALUES ('John', 'Smith', 'fresno_npi', 'Fresno', 'CA', 40, 'nutritionist', 'suspect');
```

## Pitfall #24: `people.pipelines.status` check constraint

```sql
-- ERROR: violates check constraint "pipelines_status_check"
INSERT INTO people.pipelines (..., status) VALUES (..., 'new');

-- CORRECT
INSERT INTO people.pipelines (..., status) VALUES (..., 'suspect');
```

## Pitfall #25: No full_name column

```sql
-- ERROR
INSERT INTO people.people (full_name, ...) VALUES ('John Smith', ...);

-- CORRECT
INSERT INTO people.people (first_name, last_name, ...) VALUES ('John', 'Smith', ...);
```

## Correct Working Pattern (Verified Jul 19, 2026)

```python
# Step 1: Insert into people.people with valid columns only
sql = f"INSERT INTO people.people (first_name, last_name, source, city, state, lead_score, occupation, status) VALUES ('{first}', '{last}', 'fresno_npi_dreambig', '{city}', 'CA', 40, '{taxonomy}', 'suspect') ON CONFLICT DO NOTHING RETURNING id;"

# Step 2: Then link to people.pipelines  
sql = f"INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state) SELECT id, 'oliabo_nashville', 'suspect', 40, '{city}', 'CA' FROM people.people WHERE source = 'fresno_npi_dreambig' ON CONFLICT DO NOTHING;"
```

## Connection Pattern

```bash
# people_unified uses Unix socket, no password
psql -U successbrian -d people_unified -t -A -F "," -c "SQL HERE"
```