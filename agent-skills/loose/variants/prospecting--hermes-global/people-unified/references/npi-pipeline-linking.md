# NPI → Pipeline Linking Pattern

## Problem
NPI Registry API inserts produce `people.people` rows but don't always link to `people.pipelines`. The `pipelines` table has no `source` column, so the batch-insert script must link newly inserted person IDs separately.

## Correct Pipeline INSERT

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score)
SELECT p.id, 'oliabo_atlanta', 'suspect', p.city, p.state, p.lead_score
FROM people.people p
WHERE p.source LIKE 'npi_atlanta_<city>%'
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_atlanta'
  )
ON CONFLICT DO NOTHING;
```

## Batch Pattern for 50+ New Suburbs

When you've added NPI providers for many new suburbs and need to link them all to a pipeline:

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score)
SELECT p.id, 'oliabo_atlanta', 'suspect', p.city, p.state, p.lead_score
FROM people.people p
WHERE p.source LIKE 'npi_atlanta_%'
  AND p.source NOT LIKE 'npi_atlanta_atlanta%'   -- exclude already-linked sources
  AND p.source NOT LIKE 'npi_atlanta_marietta%'
  ... (list all previously linked sources to exclude)
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_atlanta'
  )
ON CONFLICT DO NOTHING;
```

The `NOT LIKE` exclusion list prevents re-processing suburbs that already have pipeline entries, while the `NOT EXISTS` catch-all handles any edge cases.

## Why This Matters

- `pipelines` has NO `source` column — attempting `INSERT INTO pipelines (..., source, ...)` throws `column does not exist`
- The source identifier lives on `people.people.source`
- `ON CONFLICT DO NOTHING` is safe even without a unique constraint (it just has no effect on duplicates)
- For the `people.people` table (200M+ rows), keep the WHERE clause selective to avoid timeouts
