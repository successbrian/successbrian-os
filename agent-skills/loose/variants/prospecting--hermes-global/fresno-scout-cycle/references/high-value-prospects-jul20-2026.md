# High-Value Fresno Prospects — Verified Jul 20, 2026

## Verified Email Contacts (Score ≥ 80)

### Nutrition/Dietitian Professionals
| Name | City | Phone | Occupation |
|------|------|-------|------------|
| Elizabeth Akbiyikian | Fresno | 209-829-9461 | Nutritionist |
| Helen Alexanderson-Lee | Fresno | 310-867-4098 | Ph.D., R.D. - Dietitian, Registered, Nutrition, Pediatric |
| Horeya Hussein | Fresno | 313-638-0247 | R.D. - Dietitian, Registered |
| Danielle Lee | Fresno | 415-758-3264 | R.D. - Dietitian, Registered |
| Leena Muhanna | Fresno | 419-464-8581 | Dietitian, Registered |
| Jana Mowrer | Fresno | 209-769-0440 | MPH, RDN - Dietitian, Registered |

### MLM Consultants (Score 55)
| Name | City | Company | Email Status |
|------|------|---------|--------------|
| Cristi Newport | Fresno | Arbonne Independent Consultant | Phone only |
| Jeannie Siroky | Fresno | Norwex Independent Consultant | Phone only |
| Diana Sandoval | Fresno | Scentsy Independent Lead Consultant | Phone only |
| Carrie Minturn | Fresno | Norwex Independent Consultant | Phone only |
| Ashley Wandzell | Fresno | Scentsy Consultant | Phone only |
| Johanna Chepernich | Fresno | Norwex Sales Consultant | Phone only |
| Kristin Glass | Fresno | Arbonne Consultant | Phone only |
| Mario Olmos | Fresno | Herbalife Independent Distributor | Phone only |

### Massage Therapists (Verified Emails)
| Name | City | Phone | Notes |
|------|------|-------|-------|
| Tommy Dobbins | Fresno | 209-326-4992 | |
| Stefan Alvidrez | Fresno | 253-736-4391 | MS, ATC credentials |
| Nyssa Mobley | Fresno | 310-738-3352 | |
| Yegue Badigue | Fresno | 559-205-5135 | |
| Steven Turley | Fresno | 559-222-4802 | |
| Pakou Vue | Fresno | 559-224-8217 | |
| Melinda Armendariz | Fresno | 559-232-8630 | Multiple credentials |
| Lisa Anderson | Fresno | 559-270-3791 | |

## Ecosystem Central Verified Emails (Quality Score ≥ 50)

| Name | City | Email | Source |
|------|------|-------|--------|
| Patrick Bafuma | Fresno | pbafuma53366@direct.garnethealth.org | fresno_search |
| Muhammad Choudhry | Fresno | tahir-yaqub@atwatermedical.e-mdsdirect.com | fresno_search |
| Anina Bacon | Fresno | abacon56098@direct.valleymed.org | fresno_search |
| Vy Ha | Fresno | vyt@boswell.emadirect.md | fresno_search |

## Verification Query Pattern

```sql
-- High-score CA prospects with verified contact
SELECT p.first_name, p.last_name, p.city, p.primary_email, p.occupation, pl.lead_score
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno'
  AND UPPER(p.state) = 'CA'
  AND pl.lead_score >= 80
  AND p.primary_email IS NOT NULL
ORDER BY pl.lead_score DESC NULLS LAST;

-- MLM consultants with occupation matching known brands
SELECT p.first_name, p.last_name, p.city, p.occupation
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno'
  AND UPPER(p.state) = 'CA'
  AND (p.occupation ILIKE '%arbonne%' 
       OR p.occupation ILIKE '%norwex%' 
       OR p.occupation ILIKE '%scentsy%'
       OR p.occupation ILIKE '%herbalife%'
       OR p.occupation ILIKE '%plexus%'
       OR p.occupation ILIKE '%pampered%')
ORDER BY pl.lead_score DESC NULLS LAST;
```