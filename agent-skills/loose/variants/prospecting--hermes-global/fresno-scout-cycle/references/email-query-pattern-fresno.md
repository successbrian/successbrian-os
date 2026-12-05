# Email Query Pattern (Verified Jul 15, 2026)

## Working Email Query for Fresno Scout
The `people.emails` table join may timeout on large datasets. Use `primary_email` field instead:

```sql
SELECT COUNT(DISTINCT p.id) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND p.primary_email IS NOT NULL;
```

## Results (Jul 15, 2026)
- fresno_email_count: 1,668 (primary_email)
- fresno_email_coverage: 2.8%

## Alternative (emails table) - Timeout Risk
```sql
SELECT COUNT(DISTINCT e.person_id)
FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno';
```

This query may timeout (15s limit) on large datasets. Prefer `primary_email` field for cron execution.