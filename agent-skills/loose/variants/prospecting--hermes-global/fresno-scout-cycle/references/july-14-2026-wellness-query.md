# Wellness Lead Query Pattern (Jul 14, 2026 Verified)

## Query that Returns 1,509 Leads

```sql
SELECT COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND (p.occupation ILIKE '%health%' 
     OR p.occupation ILIKE '%wellness%' 
     OR p.occupation ILIKE '%fitness%' 
     OR p.occupation ILIKE '%coach%' 
     OR p.occupation ILIKE '%trainer%' 
     OR p.occupation ILIKE '%nutrition%' 
     OR p.occupation ILIKE '%massage%');
```

This broader query captures:
- Health professionals (physicians, nurses, etc.)  
- Wellness practitioners (massage therapists, nutritionists)
- Fitness coaches and trainers
- Nutrition specialists

Returns **1,509 leads** vs **507** in the earlier narrower query.

## Source Breakdown (Top 10 - Jul 14, 2026 Verified)

| Source | Count |
|--------|-------|
| fresno_search | 23,408 |
| npi_fresno | 11,165 |
| npi_fresno_metro | 7,754 |
| irs990 | 3,477 |
| npi_visalia | 2,961 |
| npi_clovis | 2,238 |
| npi_madera | 1,583 |
| npi_hanford | 1,178 |
| thatsthem_relative | 994 |
| wellness_fresno | 1,723 |

## Fresno Metro Count (75-mile radius)

```sql
SELECT COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND p.city IN ('Fresno', 'Clovis', 'Madera', 'Visalia', 'Tulare', 'Hanford');
```

Returns **40,561** leads within the Fresno metro territory.