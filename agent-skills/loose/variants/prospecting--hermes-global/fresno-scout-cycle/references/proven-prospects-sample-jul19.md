## Proven High-Value Fresno Prospects (Jul 19, 2026)

These samples demonstrate the target demographic for Dream Big Fresno outreach:

### Nutrition/Dietitian Professionals (Score 80)
```
Elizabeth Akbiyikian | Fresno, CA | 209-829-9461 | Nutritionist
Helen Alexanderson-Lee | Fresno, CA | 310-867-4098 | Ph.D., R.D. - Dietitian, Registered, Nutrition, Pediatric
Horeya Hussein | Fresno, CA | 313-638-0247 | RD - Dietitian, Registered
Danielle Lee | Fresno, CA | 415-758-3264 | R.D. - Dietitian, Registered
Sarah Laird | Fresno, CA | 559-206-7680 | Dietitian, Registered
```

### MLM Consultants (Score 80)
```
Cristi Newport | Fresno, CA | Arbonne Independent Consultant
Jeannie Siroky | Fresno, CA | Norwex Independent Consultant
Diana Sandoval | Fresno, CA | Scentsy Independent Lead Consultant
Carrie Minturn | Fresno, CA | Norwex Independent Consultant
Ashley Wandzell | Fresno, CA | Scentsy Consultant
Johanna Chepernich | Fresno, CA | Norwex Independent Sales Consultant
Kristin Glass | Fresno, CA | Arbonne Consultant
Mario Olmos | Fresno, CA | Herbalife Independent Distributor
```

### Verification Pattern
```sql
SELECT p.first_name, p.last_name, p.city, p.primary_email, p.occupation, pl.lead_score
FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA'
AND (LOWER(p.occupation) ILIKE '%nutrition%' OR LOWER(p.occupation) ILIKE '%dietitian%' OR LOWER(p.occupation) ILIKE '%arbonne%' OR LOWER(p.occupation) ILIKE '%norwex%')
AND pl.lead_score >= 70
ORDER BY pl.lead_score DESC NULLS LAST
LIMIT 20;
```