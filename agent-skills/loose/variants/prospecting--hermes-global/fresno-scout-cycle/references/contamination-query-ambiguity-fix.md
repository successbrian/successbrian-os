# Contamination Query Ambiguity Fix
**Date:** July 20, 2026

## Problem
When running contamination breakdown query:
```sql
SELECT state, COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id...
```
PostgreSQL returned: `ERROR: column reference "state" is ambiguous`

## Fix
Qualify the column reference explicitly:
```sql
SELECT p.state, COUNT(*) FROM people.people p JOIN people.pipelines pl...
```

## Full Query Pattern
```sql
SELECT p.state, COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA') 
GROUP BY p.state 
ORDER BY COUNT DESC 
LIMIT 10
```

## Lesson
Always qualify columns when both tables in a JOIN could contain the same column name. The pipelines table may have a state column or the join context may be ambiguous.