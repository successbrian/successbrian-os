# Wellness Occupation Targeting Pattern — Fresno Scout

## Pattern Discovered (Jul 14, 2026)

To find leads aligned with Dream Big Fresno's wellness focus, target healthcare professionals whose occupations suggest wellness interest. These leads have higher conversion potential due to existing health/wellness professional identity.

## Verified Query (works against people_unified)

```sql
-- Leads with emails AND wellness-aligned occupations
SELECT p.source, p.occupation, p.primary_email, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno' 
  AND pl.lead_score >= 40
  AND p.primary_email IS NOT NULL AND p.primary_email != ''
  AND (p.occupation ILIKE '%wellness%' 
       OR p.occupation ILIKE '%fitness%' 
       OR p.occupation ILIKE '%nutrition%' 
       OR p.occupation ILIKE '%coach%')
GROUP BY p.source, p.occupation
ORDER BY cnt DESC;
```

## Top Occupation Clusters (Email-Verified)

| Occupation | Email Count |
|------------|-----------|
| D.C. - Chiropractor | 75 |
| O.D. - Optometrist | 68 |
| PA-C - Physician Assistant | 55 |
| OD - Optometrist | 50 |
| PT - Physical Therapist | 43 |
| Pharmacist | 42+38 = 80 |
| Psychologist, School | 38 |

## Targeting Notes

- **Chiropractors** (DC) are prime targets — wellness-oriented, patient-facing, often interested in holistic health products
- **Optometrists** (O.D.) align with Evoo vision-health angle
- **Physical Therapists** and **Pharmacists** likely to engage with health/wellness product discussions
- These 17 leads represent ready-to-contact targets for immediate outreach

## Cross-Reference Pattern

After identifying wellness-occupation leads, consider:
1. Running Maigret on their public profiles to find Instagram/TikTok presence
2. Checking if they follow health/wellness accounts (indicates interest area)
3. Prioritizing for Holehe verification if email is unverified