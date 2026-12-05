# MLM Consultants Found in Fresno Pipeline (Jul 15, 2026)

Confirmed MLM/network marketing consultants already in the `oliabo_fresno` pipeline — ready targets for Dream Big Fresno event outreach.

## Verified Leads

| Name | Company | City | Occupation Field |
|------|---------|------|------------------|
| Cristi Newport | Arbonne | Fresno | Arbonne Independent Consultant |
| Jeannie Siroky | Norwex | Fresno | Norwex Independent Consultant |
| Diana Sandoval | Scentsy | Fresno | Scentsy Independent Lead Consultant |
| Carrie Minturn | Norwex | Fresno | Norwex Independent Consultant |
| Ashley Wandzell | Scentsy | Norwex | Scentsy Consultant |
| Johanna Chepernich | Norwex | Fresno | Norwex Independent Sales Consultant |
| Kristin Glass | Arbonne | Fresno | Arbonne Consultant |

## Query Pattern

```sql
-- Find MLM consultants in pipeline
SELECT p.first_name, p.last_name, p.city, p.occupation
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%' 
     OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%pampered%');
```

## Strategic Note

These 7 verified MLM consultants represent the core target demographic for Dream Big Fresno. They are already aware of direct-selling business models and would be receptive to:

1. Product giveaways (per Chicago event format)
2. Health/wellness product alignment (Evoo, FLEX)
3. Joe Morton's COO business opportunity talk

Priority outreach candidates for pre-event notification.