# people_unified SQL Insert Pitfalls (Jul 19, 2026 Discovery)

When inserting leads into people_unified from NPI discovery scripts, avoid these common SQL schema pitfalls.

## Pitfall #23: `notes` column does NOT exist in `people.people`

```sql
-- ERROR: column "notes" of relation "people" does not exist
INSERT INTO people.people (first_name, last_name, source, city, state, lead_score, occupation, status, notes) 
VALUES ('John', 'Smith', 'fresno_npi', 'Fresno', 'CA', 40, 'nutritionist', 'new', 'NPI provider');
```

**Fix:** Remove `notes` column from INSERT statements. The table has no such column. Use `status='suspect'` or other valid values instead.

## Pitfall #24: `people.pipelines.status` check constraint violation

```sql
-- ERROR: new row violates check constraint "pipelines_status_check"
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score) 
VALUES (12345, 'oliabo_nashville', 'new', 40);
```

**Discovery:** The constraint only accepts 'prospect' or 'suspect' values. 'new' is not valid.

**Fix:** Use 'suspect' for unverified leads, 'prospect' for higher-confidence targets.
```sql
INSERT INTO people.pipelines (...) VALUES (..., 'suspect', ...);  -- Correct
```

## Pitfall #25: RETURNING id pattern fails silently on ON CONFLICT

When using `ON CONFLICT DO NOTHING RETURNING id`, no ID is returned if the row already exists. For bulk scripts checking duplicates, this returns empty string and breaks the pipeline link.

**Fix:** Use separate INSERT for pipeline after people insert completes:
```sql
-- Insert into people first
INSERT INTO people.people (...) VALUES (...) ON CONFLICT DO NOTHING;

-- Then batch-link to pipeline (avoiding duplicates)
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state)
SELECT id, 'oliabo_nashville', 'suspect', 40, city, state
FROM people.people 
WHERE source = 'fresno_npi_dreambig' 
AND id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_nashville');
```

## Correct Insert Pattern (Working as of Jul 19, 2026)

```python
# people_unified INSERT with valid columns
sql = f"INSERT INTO people.people (first_name, last_name, source, city, state, lead_score, occupation, status) VALUES ('{first}', '{last}', 'fresno_npi_dreambig', '{city}', 'CA', 40, '{taxonomy}', 'suspect')"

# Pipeline INSERT with valid status value  
sql = f"INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state) VALUES ({id}, 'oliabo_nashville', 'suspect', 40, '{city}', 'CA') ON CONFLICT DO NOTHING"
```