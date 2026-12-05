## Contamination Source Queries

### Query for competitor-state records (cross-promo targets)
```sql
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation, p.primary_email
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = '<your_pipeline>'
AND UPPER(p.state) IN ('GA', 'TX', 'TN', 'FL', 'OH', 'CO', 'SD', 'PA')
AND p.primary_email IS NOT NULL;
```

### Query for IRS990 contamination detection
```sql
SELECT pl.notes, p.city, p.state, COUNT(*) as count
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = '<your_pipeline>'
AND p.state IS NOT NULL AND UPPER(p.state) != 'CA'
AND pl.notes LIKE '%Dream Big%'
GROUP BY pl.notes, p.city, p.state
ORDER BY count DESC;
```

### Null lead score detection
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '<your_pipeline>' AND lead_score IS NULL;
```