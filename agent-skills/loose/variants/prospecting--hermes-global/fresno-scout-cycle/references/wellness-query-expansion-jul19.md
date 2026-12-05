# Wellness Occupation Query Expansion — July 19, 2026

## Query Evolution

The wellness occupation targeting query was expanded on July 19 to capture additional health professionals relevant to Dream Big Fresno audience:

```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno'
AND (p.occupation ILIKE '%wellness%' 
     OR p.occupation ILIKE '%health%' 
     OR p.occupation ILIKE '%fitness%'
     OR p.occupation ILIKE '%nutrition%'
     OR p.occupation ILIKE '%coach%' 
     OR p.occupation ILIKE '%trainer%'
     OR p.occupation ILIKE '%massage%' 
     OR p.occupation ILIKE '%acupunct%');
```

## Results Comparison

| Query Version | Wellness Leads |
|--------------|----------------|
| Basic (Jul 15) | 1,345 |
| Expanded (Jul 19) | 1,633 |
| Difference | +288 (21% increase) |

## Key Additions

- `massage%` — captures massage therapists (relevant for wellness/spa professionals)
- `acupunct%` — captures acupuncturists (alternative health practitioners)
- `ILIKE` (case-insensitive) — captures mixed-case occupation values

## NPI Taxonomy Coverage

The expanded query aligns with NPI provider taxonomies already in the pipeline:
- Massage therapists: 535 in npi_fresno_metro
- Acupuncturists: (check source for count)

## Recommendation

Use the expanded query for all Fresno wellness targeting. Consider adding:
- `chiropract%` — chiropractors (586 in npi_fresno_metro)
- `yoga` — yoga instructors/studio owners
- `dietitian%` — nutrition professionals (640 combined in npi_fresno_metro)