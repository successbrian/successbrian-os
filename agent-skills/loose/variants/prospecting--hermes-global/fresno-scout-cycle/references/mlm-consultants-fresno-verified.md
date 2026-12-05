# MLM Consultants Verified — Fresno Metro (Jul 14, 2026)

## Query
```sql
SELECT p.occupation, p.city, p.state, p.first_name, p.last_name
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%'
     OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%herbalife%'
     OR p.occupation ILIKE '%evoo%' OR p.occupation ILIKE '%flex%');
```

## Verified Results (8 total)

| Occupation | City | State | First | Last |
|------------|------|-------|-------|------|
| Arbonne Independent Consultant | Fresno | CA | Cristi | Newport |
| Norwex Independent Consultant | Fresno | CA | Jeannie | Siroky |
| Scentsy Independent Lead Consultant | Fresno | CA | Diana | Sandoval |
| Norwex Independent Consultant | Fresno | CA | Carrie | Minturn |
| Scentsy Consultant | Fresno | CA | Ashley | Wandzell |
| Norwex Independent Sales Consultant | Fresno | CA | Johanna | Chepernich |
| Arbonne Consultant | Fresno | CA | Kristin | Glass |
| Herbalife Independent Distributor | Fresno | CA | Mario | Olmos |

## Brand Breakdown
- Arbonne: 2 leads
- Norwex: 3 leads  
- Scentsy: 2 leads
- Herbalife: 1 lead

All are in Fresno city proper. These are high-value targets for Dream Big Fresno outreach.