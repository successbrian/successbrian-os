# Case-Insensitive Contamination Detection

## Problem
City name fields in the people table use mixed case (Fresno/fresno/FRESNO). Exact-match queries against Fresno metro cities undercount contamination by ~1,700 records.

## Solution
Always use `LOWER()` for case-insensitive city matching:

```sql
-- CORRECT — case-insensitive contamination check
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND LOWER(p.city) NOT IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND p.state = 'CA';
```

## Query Pattern for Contaminated Records
To get the actual contaminated records by city/state:

```sql
SELECT 
    p.city, 
    p.state, 
    COUNT(*) as cnt
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND LOWER(p.city) NOT IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND p.state = 'CA'
GROUP BY p.city, p.state
ORDER BY cnt DESC;
```

## Session Results (Jul 14, 2026)
- Exact-match query: ~1,200 contaminated records  
- Case-insensitive query: **1,713 contaminated records**
- Top contaminated cities: Porterville (88), Chowchilla (87), Selma (61), Lemoore (47), Los Angeles (50)

## Cleanup Pattern
For contamination outside 75-mile radius, either:
1. Remove from pipeline (if clearly wrong territory)
2. Reassign to correct city scout (if another Oliabo city owns that territory)