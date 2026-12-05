# Contamination Breakdown - July 20, 2026 Verification

## Query Pattern (Works in psql)
```sql
SELECT p.state, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state 
ORDER BY cnt DESC
```

## Verified Results (July 20, 2026)
| State | Count | Notes |
|-------|-------|-------|
| TX | 179 | Highest contamination source |
| NM | 167 | Second highest |
| TN | 25 | Cross-promo candidate (Nashville) |
| FL | 15 | |
| OH | 13 | |
| CO | 12 | |
| IL | 7 | Past Chicago event (June 24) |
| SD | 6 | |
| PA | 3 | |
| GA | 1 | Atlanta competitor event (Aug 15) |

**Total out-of-state contamination**: 428

## Key Pitfall: Ambiguous column reference
The query `SELECT state, COUNT(*)...` fails with "column reference state is ambiguous" because both tables have a state column. Always prefix with table alias: `p.state`.

## Cross-Promo Threshold Rule
Only initiate cross-promo when contaminated state has ≥10 wellness/fitness/MLM leads with ≥50% email coverage. GA has 1 record (Kasey Swafford-Forrest, RN) which is healthcare-focused, not wellness/MLM — cross-promo not viable.