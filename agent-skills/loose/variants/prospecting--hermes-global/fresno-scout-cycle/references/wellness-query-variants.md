# Wellness Occupation Query Patterns — Fresno Scout

## Narrow Query (Email + Lead Score Filtered)
From `references/wellness-occupation-targeting.md`:
```sql
SELECT p.source, p.occupation, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno' 
  AND pl.lead_score >= 40
  AND p.primary_email IS NOT NULL 
  AND (p.occupation ILIKE '%wellness%' 
       OR p.occupation ILIKE '%fitness%' 
       OR p.occupation ILIKE '%nutrition%' 
       OR p.occupation ILIKE '%coach%')
```

Verified count: **774 wellness leads** (email-verified)

## Broad Query (All Wellness/Fitness Leads, No Filter)
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%health%'
     OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%nutrition%'
     OR p.occupation ILIKE '%coach%' OR p.occupation ILIKE '%trainer%');
```

Verified count: **5,666 leads** (Jul 14, 2026)

## Recommendation
Use the broad query for complete lead counts. Use the narrow query for immediate outreach targeting (email-verified, scored leads).