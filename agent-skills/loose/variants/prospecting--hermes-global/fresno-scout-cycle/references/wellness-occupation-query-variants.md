# Wellness Occupation Query Variants - Fresno Scout

## Query Scope Variants

Different wellness queries produce significantly different counts. Use the appropriate variant based on need.

### Broad Wellness Query (Health + Wellness Fields Only)
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND UPPER(p.state) IN ('CA')
AND (LOWER(p.occupation) ILIKE '%wellness%' 
     OR LOWER(p.occupation) ILIKE '%fitness%' 
     OR LOWER(p.occupation) ILIKE '%health%' 
     OR LOWER(p.occupation) ILIKE '%nutrition%' 
     OR LOWER(p.occupation) ILIKE '%massage%' 
     OR LOWER(p.occupation) ILIKE '%acupunct%');
```
**Typical yield:** ~1,600-1,700 leads (core health/wellness/fitness)

### Expanded Wellness Query (Full MLM-Inclusive)
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND UPPER(p.state) IN ('CA')
AND (LOWER(p.occupation) ILIKE '%wellness%'
     OR LOWER(p.occupation) ILIKE '%fitness%'
     OR LOWER(p.occupation) ILIKE '%health%'
     OR LOWER(p.occupation) ILIKE '%nutrition%'
     OR LOWER(p.occupation) ILIKE '%massage%'
     OR LOWER(p.occupation) ILIKE '%acupunct%'
     OR LOWER(p.occupation) ILIKE '%chiropract%'
     OR LOWER(p.occupation) ILIKE '%yoga%'
     OR LOWER(p.occupation) ILIKE '%coach%'
     OR LOWER(p.occupation) ILIKE '%mlm%'
     OR LOWER(p.occupation) ILIKE '%network marketing%'
     OR LOWER(p.occupation) ILIKE '%independent distributor%');
```
**Typical yield:** ~3,100-3,200 leads (includes MLM consultants)

## Usage Guidance

- **Broad query:** Use for general wellness market sizing
- **Expanded query:** Use for lead generation targeting the full MLM/wellness/health/fitness cohort

## Verified Counts (July 19, 2026)

| Query Variant | Count | Notes |
|-------------|-------|-------|
| Broad (6 patterns) | 1,615 | Core wellness leads |
| Expanded (12 patterns) | 3,188 | Includes MLM overlap |

The difference (~1,573 leads) represents fitness coaches, yoga instructors, and MLM/network marketing professionals who would attend Dream Big Fresno.