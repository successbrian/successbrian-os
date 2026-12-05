# Fresno Lead Discovery Queries — Verified Jul 20, 2026

## Wellness/Fitness/Health/Nutrition Leads (CA Only)
```sql
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND UPPER(p.state) = 'CA' 
AND (p.occupation ILIKE '%wellness%' 
     OR p.occupation ILIKE '%fitness%' 
     OR p.occupation ILIKE '%health%' 
     OR p.occupation ILIKE '%nutrition%' 
     OR p.occupation ILIKE '%massage%' 
     OR p.occupation ILIKE '%acupunct%');
```
**Result (Jul 20):** 1,784 leads

## MLM Consultants (CA Only)
```sql
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND UPPER(p.state) = 'CA' 
AND (p.occupation ILIKE '%arbonne%' 
     OR p.occupation ILIKE '%norwex%' 
     OR p.occupation ILIKE '%scentsy%' 
     OR p.occupation ILIKE '%pampered%' 
     OR p.occupation ILIKE '%plexus%' 
     OR p.occupation ILIKE '%itworks%' 
     OR p.occupation ILIKE '%herbalife%' 
     OR p.occupation ILIKE '%dottera%' 
     OR p.occupation ILIKE '%evoo%' 
     OR p.occupation ILIKE '%flex%' 
     OR p.occupation ILIKE '%mlm%');
```
**Result (Jul 20):** 8 leads

## Sample Wellness Leads (CA)
```sql
SELECT p.first_name, p.last_name, p.city, p.occupation 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND UPPER(p.state) = 'CA' 
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' 
     OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%' 
     OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%')
LIMIT 10;
```

## Athletic Trainers & Health Coaches with Emails
```sql
SELECT p.first_name, p.last_name, p.city, p.occupation, p.primary_email 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND UPPER(p.state) = 'CA' 
AND (p.occupation ILIKE '%coach%' OR p.occupation ILIKE '%trainer%') 
AND p.primary_email IS NOT NULL;
```

## Out-of-State Contamination (Cross-Promo Targets)
```sql
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND p.state IS NOT NULL 
AND UPPER(p.state) NOT IN ('CA') 
LIMIT 10;
```

## Lead Source Breakdown (Jul 20)
```sql
SELECT p.source, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
GROUP BY p.source 
ORDER BY cnt DESC LIMIT 15;
```
**Results:** See cycle-config-jul20-update.md for full breakdown