# Data Integrity: Verify Inserts After Discovery

## Problem

Discovered leads documented in reference files are **not automatically in the DB**. The Jul 11, 2026 cycle found a reference file (`2026-07-11-church-discovery-firstpresat.md`) with 22 fully documented church staff leads (names, verified emails, psycopg2 insertion code) — but the database had **zero records** from that source. The extraction documented the leads but the INSERT step was never completed.

## Root Cause

The cycle workflow has two distinct phases:
1. **Extract → document** (save extraction results as a reference .md file)
2. **Insert → persist** (write to `people.people` + `people.emails` + `people.pipelines`)

These are separate steps and one does not imply the other. A cycle that extracts and documents has not necessarily inserted.

## Prevention: Post-Discovery QA Check

### 1. IMAGE THE INSERT before moving on

After executing any INSERT batch, immediately run verification:

```sql
-- Confirm people were inserted by source tag
SELECT first_name, last_name, primary_email, occupation, lead_score
FROM people.people
WHERE source = 'firstpresatl_church_staff'
ORDER BY lead_score DESC;

-- Confirm pipeline entries exist for them
SELECT COUNT(*) FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE p.source = 'firstpresatl_church_staff'
  AND pl.pipeline = 'oliabo_atlanta';

-- Confirm emails landed
SELECT COUNT(*) FROM people.emails e
JOIN people.people p ON p.id = e.person_id
WHERE p.source = 'firstpresatl_church_staff';
```

### 2. Compare inserted count to expected count

```python
if len(inserted_ids) != len(expected_leads):
    print(f"WARNING: Inserted {len(inserted_ids)} but expected {len(expected_leads)}")
    # Investigate: ON CONFLICT skipping duplicates? Schema mismatch?
```

### 3. Check the pipeline total reflects the addition

If pipeline was at N before and should be N+K after, verify:

```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';
-- Should be N+K (or N+K-minus-duplicates)
```

## Guidelines

- **Reference files are documentation, not storage.** A .md file describing leads means discovery completed, not insertion completed.
- **INSERT in the same cycle** that does the extraction. Do not defer to a later cycle.
- **Use `RETURNING id`** on the INSERT to capture generated PKs for immediate pipeline and email table inserts.
- **Log the count** in the cycle report so subsequent cycles can confirm.

## psycopg2 Insertion Template (proven pattern)

```python
import psycopg2, psycopg2.extras, json

conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
cur = conn.cursor()

# Build rows
rows = [(fn, ln, "Atlanta", "GA", source, score, occ, ["geo:atlanta_25mi"], email,
         json.dumps({"church": church_name, "role": occ}))
        for fn, ln, email, occ, score in staff]

# Insert with RETURNING id
psycopg2.extras.execute_values(
    cur,
    "INSERT INTO people.people "
    "(first_name, last_name, city, state, source, lead_score, "
    "occupation, tags, primary_email, extra_data) VALUES %s "
    "RETURNING id",
    rows,
    template="(%s, %s, %s, %s, %s, %s, %s, %s::text[], %s, %s::jsonb)",
    page_size=200
)
inserted_ids = [row[0] for row in cur.fetchall()]
conn.commit()

# Create email records
email_rows = [(pid, email, "work", "valid", source)
              for pid, (fn, ln, email, occ, score) in zip(inserted_ids, staff)]
psycopg2.extras.execute_values(
    cur,
    "INSERT INTO people.emails "
    "(person_id, email, email_type, holehe_status, source) VALUES %s "
    "ON CONFLICT DO NOTHING",
    email_rows,
    template="(%s, %s, %s, %s, %s)",
    page_size=200
)
conn.commit()

# Create pipeline entries
pipeline_rows = [(pid, 'oliabo_atlanta', 'suspect', 'church_scrape') for pid in inserted_ids]
psycopg2.extras.execute_values(
    cur,
    "INSERT INTO people.pipelines "
    "(person_id, pipeline, status, entry_method) VALUES %s "
    "ON CONFLICT DO NOTHING",
    pipeline_rows,
    template="(%s, %s, %s, %s)",
    page_size=200
)
conn.commit()

# VERIFY: count what was inserted
cur.execute("SELECT COUNT(*) FROM people.people WHERE source = %s", (source,))
inserted_count = cur.fetchone()[0]
print(f"Inserted {inserted_count} people from {source} (expected {len(staff)})")

cur.close()
conn.close()
```
