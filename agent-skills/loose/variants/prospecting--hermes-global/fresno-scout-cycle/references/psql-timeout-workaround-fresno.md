# PostgreSQL Query Timeout Workaround for Large Pipelines

## Problem
SQL queries against `people.people` for occupation filtering timeout (15s) on large datasets.

## Observed
```sql
-- This times out (15s limit)
SELECT first_name, last_name, city, occupation, source
FROM people.people 
WHERE occupation ILIKE '%arbonne%' OR occupation ILIKE '%norwex%';
```

## Root Cause
The `people.people` table contains millions of rows. Unfiltered queries scan broadly.

## Workaround
Always add source filter to limit scope:
```sql
-- This works (fresno_searxng only has 8 rows)
SELECT first_name, last_name, city, occupation, source
FROM people.people 
WHERE source = 'fresno_searxng'
AND (occupation ILIKE '%arbonne%' OR occupation ILIKE '%norwex%');
```

## Alternative for Email Counts
Use JOIN-limited count instead of table-wide:
```sql
SELECT COUNT(DISTINCT e.person_id)
FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno';
```

## See Also
- `references/query-timeout-large-pipeline.md` — Original issue documentation
- `references/pipeline-source-count-query.md` — Correct query patterns