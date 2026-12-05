# Contamination Cleanup Verification — Fresno Scout

## Issue
NPI Registry API has loose city filtering for large taxonomies. Leads from other cities/states can appear in Fresno pipeline.

## Detection Query (Case-Insensitive)
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND LOWER(p.city) NOT IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND p.state = 'CA';
```

Verified (Jul 14, 2026): **1,713 contaminated records**

## Contamination by Source
```sql
SELECT source, COUNT(*) as cnt 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND LOWER(p.city) NOT IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND p.state = 'CA'
GROUP BY source 
ORDER BY cnt DESC;
```

Results:
- npi_fresno: 681
- npi_visalia: 264
- npi_hanford: 132
- npi_madera: 110
- npi_clovis: 102
- npi_tulare: 76
- fresno_search: 348

## chicago_search Check
To verify Chicago-to-Fresno mislabel cleanup:
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND source = 'chicago_search';
```

Verified (Jul 14, 2026): **0 chicago_search records** - contamination cleaned.

## Lesson
Always use case-insensitive (`LOWER()`) matching for city names. The database has mixed-case entries (Fresno/fresno/FRESNO) that cause undercounts without `LOWER()`.