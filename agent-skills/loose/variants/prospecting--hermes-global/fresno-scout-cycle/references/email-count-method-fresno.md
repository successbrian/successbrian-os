# Email Count Methods - Fresno Pipeline (July 14, 2026)

## Query Variants Observed

### Method 1: DISTINCT primary_email from people.people
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND p.primary_email IS NOT NULL;
```
Result: ~1,499 (baseline in skill docs)

### Method 2: JOIN people.emails table with DISTINCT
```sql
SELECT COUNT(DISTINCT e.person_id)
FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno';
```
Result: 81 (July 14, 2026 cycle)

## Recommendation

Use **Method 1** (primary_email table) as the canonical email count. The `people.emails` table may be incomplete or contain a subset of verified emails. The `primary_email` column in `people.people` is the authoritative source for email coverage metrics.

Both queries are valid, but for consistency with baseline metrics, prefer the primary_email approach.