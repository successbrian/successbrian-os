# NPI Batch Insert Pattern (verified 2026-08-11)

## Problem: Argument List Too Long

Inserting 2,500+ NPI records in a single `psql -c "INSERT ... VALUES (...),(...),..."` call fails with:

```
OSError: [Errno 7] Argument list too long: 'psql'
```

Linux `ARG_MAX` is ~2MB. A 2,500-row VALUES clause exceeds this.

## Fix: Batch in Chunks of 300

```python
batch_size = 300
total_inserted = 0

for i in range(0, len(new_leads), batch_size):
    batch = new_leads[i:i+batch_size]
    values = []
    for lead in batch:
        fn = lead['first_name'].replace("'", "''")
        ln = lead['last_name'].replace("'", "''")
        occ = lead['specialty'].replace("'", "''")
        extra = json.dumps({'npi': lead['npi'], 'source_type': 'npi_individual'}).replace("'", "''")
        values.append(f"('{fn}', '{ln}', 'atlanta_search', 'CA', '{lead['city']}', '{occ}', 40, '{extra}', NOW(), NOW())")

    sql = f"""INSERT INTO people.people (first_name, last_name, source, state, city, occupation, lead_score, extra_data, created_date, last_contact)
              VALUES {','.join(values)} ON CONFLICT DO NOTHING;"""

    subprocess.run(['psql', '-h', '127.0.0.1', '-p', '5432', '-U', 'successbrian',
                    '-d', 'people_unified', '-c', sql], ...)
    total_inserted += len(batch)
```

**Why 300:** Stays well under `ARG_MAX` while keeping round-trips reasonable for 2,500+ records. Tested with 2,544 records across 9 batches.

## NPI Number Field Location

The NPI number is at the **top level** of each result object:

```python
# CORRECT
npi = provider.get('number', '')

# WRONG - returns None, breaks dedup
npi = provider.get('basic', {}).get('npi', '')
```

**Pitfall:** Using `basic.get('npi')` silently returns `None` for every record. Dedup checks against existing NPIs will never match, causing redundant API queries and duplicate inserts.

## Dedup Strategy

1. Load existing NPIs into a Python `set` at cycle start
2. Check `str(npi) in existing_npi` before appending to `new_leads`
3. Add to set immediately after to prevent intra-cycle duplicates

```python
existing_npi = set()
result = pg_unified("SELECT extra_data->>'npi' FROM people.people WHERE source = 'atlanta_search' AND extra_data->>'npi' IS NOT NULL;")
for line in result.strip().split('\n'):
    if line.strip():
        existing_npi.add(line.strip())
```

## Pipeline Linking After Insert

Use `created_date >= NOW() - INTERVAL 'X minutes'` to target only the batch you just inserted:

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score, created_at, updated_at)
SELECT p.id, 'oliabo_atlanta', 'suspect', p.city, p.state, p.lead_score, NOW(), NOW()
FROM people.people p
WHERE p.source = 'atlanta_search'
  AND p.created_date >= NOW() - INTERVAL '10 minutes'
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_atlanta'
  );
```
