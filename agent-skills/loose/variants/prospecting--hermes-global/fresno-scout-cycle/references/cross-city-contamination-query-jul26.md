# People Unified Cross-City Contamination Query (Verified Jul 26, 2026)

## Query for Verifying Cross-City Scout Contamination
```sql
SELECT pl.pipeline, p.state, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline IN ('oliabo_nashville', 'oliabo_atlanta', 'oliabo_chicago') 
GROUP BY pl.pipeline, p.state 
ORDER BY pl.pipeline, cnt DESC;
```

## Critical Finding
All cross-city scouts show **100% CA contamination**:
- oliabo_nashville: 1,879 CA leads, 0 TN leads
- oliabo_atlanta: 100 CA leads, 0 GA leads
- oliabo_chicago: 3,458 CA leads, 0 IL leads

## Interpretation
When a scout shows leads ONLY in the state of the primary pipeline (CA) and NONE in their target state (TN/GA/IL), the scout is **non-functional for cross-city promotion**.

## Hub Registration Check
```sql
-- Verify via A2A hub
rpc.discover -> agents_known
agents/list -> check if scout appears with active status
```

If a scout does not appear in `agents_known` or shows `status: offline`, they cannot receive cross-promo messages even if contamination were fixed.