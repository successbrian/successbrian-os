### Pitfall #23 — `people.people` has no `organization_name` column — use `occupation` ILIKE for MLM brand detection

The MLM consultant query in the template uses `p.occupation ILIKE '%arbonne%'`, etc. This works correctly because the MLM brands appear in the `occupation` column, not `organization_name`. If you attempt to select `p.organization_name`, you will get:

```
ERROR: column p.organization_name does not exist
```

Verified working pattern for MLM consultant discovery:
```sql
-- Use occupation only — organization_name column does not exist
SELECT p.occupation, p.city, p.state, p.first_name, p.last_name
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%'
     OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%herbalife%'
     OR p.occupation ILIKE '%evoo%' OR p.occupation ILIKE '%flex%');
```

Verified count (Jul 14, 2026): 8 MLM consultants in Fresno metro.