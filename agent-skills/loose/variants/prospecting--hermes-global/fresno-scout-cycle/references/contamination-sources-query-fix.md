# Contamination Sources Query Fix (Jul 20, 2026)

## Problem
The contamination sources query in early versions returned empty results when querying for source names of out-of-state leads. The LEFT JOIN to `people.sources` returned no rows.

## Root Cause
The query was syntactically correct but the data showed that when `source_id` is NULL for certain records, or when the join path differs from expected schema, no source names are returned.

## Working Query Pattern
```sql
SELECT s.name as source_name, COUNT(*) as cnt
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
LEFT JOIN people.sources s ON p.source_id = s.id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND p.state IS NOT NULL 
AND UPPER(p.state) NOT IN ('CA')
GROUP BY s.name 
ORDER BY cnt DESC
```

## Diagnosis Pattern
When contamination sources query returns empty, check:
1. Verify records exist: `SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl...` (should match contamination count)
2. Check for NULL source_ids: `SELECT COUNT(*) FROM people.people WHERE source_id IS NULL`
3. Check the actual join path: `SELECT p.state, s.name FROM people.people p LEFT JOIN people.sources s...` with LIMIT

## Quick Verification
```python
# First, verify contamination exists
result = query_db("SELECT state, COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.state IS NOT NULL AND UPPER(p.state) != 'CA' GROUP BY p.state")

# Then check sources
result = query_db("SELECT s.name, COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id LEFT JOIN people.sources s ON p.source_id = s.id WHERE pl.pipeline = 'oliabo_fresno' AND p.state IS NOT NULL AND UPPER(p.state) NOT IN ('CA') GROUP BY s.name ORDER BY COUNT(*) DESC")
```

Note: Some contamination records may have NULL source_id, leading to NULL source names in results.