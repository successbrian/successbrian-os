# Out-of-State Contamination Queries - Jul 20, 2026

## Pitfall: Column Ambiguity in JOIN Queries

When querying `people.people` and `people.pipelines` joined together, both tables have a `state` column. The query must explicitly qualify which table's `state` column to use.

### ❌ BROKEN (column ambiguity error)
```sql
SELECT state, COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND state IS NOT NULL 
  AND UPPER(state) NOT IN ('CA')
GROUP BY state
```
Error: `column reference "state" is ambiguous`

### ✅ CORRECT (qualified column name)
```sql
SELECT p.state, COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state
ORDER BY COUNT(*) DESC
```

## Verified Out-of-State Breakdown (Jul 20, 2026)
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

**Total contamination**: 428 leads

## Contamination Priority
- TX (179) and NM (167) are dominant contamination sources
- TN (25) is relevant for Nashville cross-promo checks
- GA (1) is minimal — cross-promo technically possible but not meaningful

## Fix for Autonomous Cycle Scripts
Add the out-of-state breakdown query to scripts that report contamination metrics:
```python
oos_breakdown = query_db("SELECT p.state, COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.state IS NOT NULL AND UPPER(p.state) NOT IN ('CA') GROUP BY p.state ORDER BY COUNT(*) DESC")
if oos_breakdown:
    for line in oos_breakdown.split("\\n"):
        if "," in line:
            parts = line.split(",")
            report["out_of_state_breakdown"].append({"state": parts[0], "count": int(parts[1])})
```