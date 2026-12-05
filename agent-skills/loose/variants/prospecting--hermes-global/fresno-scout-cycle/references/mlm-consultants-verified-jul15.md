# Fresno MLM Consultants Verified (Jul 15, 2026)

## Verified Leads

| Name | Company | City | Notes |
|------|---------|------|-------|
| Cristi Newport | Arbonne | Fresno | Independent Consultant |
| Jeannie Siroky | Norwex | Fresno | Independent Consultant |
| Diana Sandoval | Scentsy | Fresno | Independent Lead Consultant |
| Carrie Minturn | Norwex | Fresno | Independent Consultant |
| Ashley Wandzell | Scentsy | Fresno | Consultant |
| Johanna Chepernich | Norwex | Fresno | Independent Sales Consultant |
| Kristin Glass | Arbonne | Fresno | Consultant |
| Mario Olmos | Herbalife | Fresno | Independent Distributor |

**Total count:** 8 verified MLM consultants in Fresno pipeline

## Targeting Note

These 8 leads are the **core target demographic** for Dream Big Fresno (network marketers interested in Oliabo products). None have verified emails in the pipeline — prospecting priority should include email discovery via social vetting.

## SQL Query Used

```sql
SELECT p.first_name, p.last_name, p.occupation, p.city, p.state
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%'
     OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%pampered%'
     OR p.occupation ILIKE '%plexus%' OR p.occupation ILIKE '%itworks%'
     OR p.occupation ILIKE '%herbalife%' OR p.occupation ILIKE '%dottera%'
     OR p.occupation ILIKE '%evoo%' OR p.occupation ILIKE '%flex%');
```