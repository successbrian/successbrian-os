# Dual Wellness Query Patterns (Jul 19, 2026)

## Two Query Variants, Two Different Counts

### Broad Query (~560 leads)
Query uses only core wellness/occupation terms:
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno'
AND (LOWER(p.occupation) LIKE '%wellness%'
     OR LOWER(p.occupation) LIKE '%health%'
     OR LOWER(p.occupation) LIKE '%fitness%'
     OR LOWER(p.occupation) LIKE '%coach%');
```

### Expanded Query (~3,188 leads)
Query includes full wellness/health/fitness cohort including MLM consultants and variants:
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno'
AND (LOWER(p.occupation) LIKE '%wellness%'
     OR LOWER(p.occupation) LIKE '%health%'
     OR LOWER(p.occupation) LIKE '%fitness%'
     OR LOWER(p.occupation) LIKE '%nutrition%'
     OR LOWER(p.occupation) LIKE '%massage%'
     OR LOWER(p.occupation) LIKE '%acupunct%'
     OR LOWER(p.occupation) LIKE '%chiropract%'
     OR LOWER(p.occupation) LIKE '%yoga%'
     OR LOWER(p.occupation) LIKE '%coach%'
     OR LOWER(p.occupation) LIKE '%mlm%'
     OR LOWER(p.occupation) LIKE '%network marketing%'
     OR LOWER(p.occupation) LIKE '%independent distributor%');
```

## July 19, 2026 Verified Counts
| Query Type | Count |
|------------|-------|
| Broad | 560 |
| Expanded | 3,188 |

## Recommendation
Use the **expanded query** for prospecting targeting as it captures the full cohort including MLM consultants, nutritionists, massage therapists, and social workers - all aligned with the Dream Big Fresno event profile.