---
# MLM Consultants Verified (Jul 14, 2026)

## Dream Big Fresno Target Demographic
MLM consultants are core prospects for Oliabo products at the Dream Big Fresno event.

## Verified Consultants (8 total)
| Name | Company | Occupation | Source |
|------|---------|------------|--------|
| Cristi Newport | Arbonne | Arbonne Independent Consultant | fresno_searxng |
| Kristin Glass | Arbonne | Arbonne Consultant | fresno_searxng |
| Jeannie Siroky | Norwex | Norwex Independent Consultant | fresno_searxng |
| Carrie Minturn | Norwex | Norwex Independent Consultant | fresno_searxng |
| Johanna Chepernich | Norwex | Norwex Independent Sales Consultant | fresno_searxng |
| Diana Sandoval | Scentsy | Scentsy Independent Lead Consultant | fresno_searxng |
| Ashley Wandzell | Scentsy | Scentsy Consultant | fresno_searxng |
| Mario Olmos | Herbalife | Herbalife Independent Distributor | fresno_searxng |

## Query Pattern
```sql
SELECT first_name, last_name, occupation, source
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND (p.occupation ILIKE '%norwex%' OR p.occupation ILIKE '%arbonne%' 
     OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%herbalife%'
     OR p.occupation ILIKE '%consultant%' OR p.occupation ILIKE '%independent%')
```

## Notes
- All 8 verified consultants are from `fresno_searxng` source
- Lactation consultants (Lynnette Lorch, Le Vena Tan, Larisa Walk, KAILI ACOSTA) also identified but not MLM-targeted
- Contamination check: These are all CA-based records, confirming legitimate Fresno metro targeting