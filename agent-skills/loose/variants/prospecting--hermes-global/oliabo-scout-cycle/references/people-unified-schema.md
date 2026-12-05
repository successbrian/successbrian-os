# people_unified Schema Quirks

## Critical Differences from ecosystem_central

The `people_unified.people` table has a different schema than `ecosystem_central.lead_scraper.oliabo_leads`.

| Column | `oliabo_leads` | `people_unified.people` |
|--------|----------------|-------------------------|
| `full_name` | ✅ Exists | ❌ Does NOT exist (use `first_name` + `last_name`) |
| `notes` | ✅ Exists | ❌ Does NOT exist |
| `email` | ✅ Exists | ✅ Exists as `primary_email` |
| `phone` | ✅ Exists | ✅ Exists directly |
| `lead_score` | ✅ Exists | ✅ Exists |
| `quality_score` | ✅ Exists | ❌ Does NOT exist |
| `status` | ✅ Any value | ⚠️ Check constraint on `pipelines` table |

## Insert Pitfalls

### Pitfall #1: `notes` column does not exist
```sql
-- ERROR: column "notes" of relation "people" does not exist
INSERT INTO people.people (first_name, last_name, notes, ...) VALUES (...);

-- CORRECT - remove notes column entirely
INSERT INTO people.people (first_name, last_name, ...) VALUES (...);
```

### Pitfall #2: `full_name` column does not exist
```sql
-- ERROR
INSERT INTO people.people (full_name, ...) VALUES ('John Smith', ...);

-- CORRECT
INSERT INTO people.people (first_name, last_name, ...) VALUES ('John', 'Smith', ...);
```

### Pitfall #3: `pipelines.status` check constraint
```sql
-- ERROR: violates check constraint "pipelines_status_check"
INSERT INTO people.pipelines (..., status) VALUES (..., 'new');

-- CORRECT - only these values are accepted:
-- 'suspect', 'prospect', 'customer', 'downline', 'upline', 
-- 'crossline', 'closed_won', 'closed_lost', 'dormant', 'never_approached'
INSERT INTO people.pipelines (..., status) VALUES (..., 'suspect');
```

### Pitfall #4: `lead_score` vs `quality_score`
- `people_unified` uses `lead_score` (smallint)
- `ecosystem_central` uses `quality_score` (integer)
- Do not mix them up when migrating data

## Working Insert Pattern
```sql
-- Step 1: Insert person
INSERT INTO people.people 
    (first_name, last_name, source, city, state, lead_score, occupation, status)
VALUES ('John', 'Smith', 'fresno_npi', 'Fresno', 'CA', 40, 'chiropractor', 'suspect')
ON CONFLICT DO NOTHING RETURNING id;

-- Step 2: Link to pipeline
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country)
VALUES (<id>, 'oliabo_fresno', 'suspect', 40, 'Fresno', 'CA', 'US')
ON CONFLICT DO NOTHING;
```

## Phone Field
- `people.people.phone` exists directly on the people table
- No separate phones table needed for basic inserts
- For advanced tracking, use `people.phones` table

## Email Field
- `people.people.primary_email` is nullable
- Many NPI-sourced leads have NULL emails
- Status should be `'suspect'` for leads awaiting enrichment
