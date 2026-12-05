# Cross-City Contamination Query - Verified Pattern

## Working Query (Jul 20, 2026)
```sql
SELECT p.state, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state
ORDER BY cnt DESC;
```

## Verified Results (Jul 20, 2026)
| State | Count |
|-------|-------|
| TX | 179 |
| NM | 167 |
| TN | 25 |
| FL | 15 |
| OH | 13 |
| CO | 12 |
| IL | 7 |
| SD | 6 |
| PA | 3 |
| GA | 1 |
| **Total** | **428** |

## Critical Notes
- Atlanta has only 1 contamination record (below ≥10 threshold for cross-promo)
- Texas and New Mexico together account for 346 of 428 contamination records (79%)
- DO NOT use bare `state` column - must qualify as `p.state` to avoid ambiguity errors