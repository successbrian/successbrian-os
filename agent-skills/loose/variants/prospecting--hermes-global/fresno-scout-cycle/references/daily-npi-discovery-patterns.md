# Daily NPI Discovery Patterns (Verified July 19, 2026)

## Pattern: NPI Fresno Metro Survey Yields
When running daily NPI surveys across Fresno metro cities, expect:
- **Bulk volume:** ~6,300 new leads per day (CA-only verified)
- **Sources:** Primarily `npi_fresno_metro` (taxonomies: nurse practitioner, social worker, pharmacist, dentist, physician, physical therapist, psychologist, optometrist, dietitian, chiropractor, occupational therapist, massage therapist)

## Daily Wellness Discovery Distribution
From a typical daily NPI survey:

| City | Wellness Leads Count |
|------|---------------------|
| fresno | ~95 |
| clovis | ~32 |
| visalia | ~20 |
| hanford | ~15 |
| madera | ~5 |
| tulare | ~2 |

**Ratio:** ~2.7% of daily NPI additions are wellness-relevant (169/6,373)

## Wellness Occupation Distribution (Daily NPI)
| Occupation | Daily Count | Notes |
|------------|-------------|-------|
| massage therapist | ~95% of wellness daily | Primary wellness signal |
| dietitian | ~1-2 daily | High-value prospect |
| acupuncturist | ~1-2 daily | Secondary wellness signal |
| nutritionist | Rare | Check for overlap with dietitian |

## Verification Query
```sql
-- Daily NPI wellness distribution
SELECT p.city, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND p.created_date >= CURRENT_DATE - INTERVAL '1 day' 
AND UPPER(p.state) = 'CA' 
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%nutrition%' OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%') 
GROUP BY p.city 
ORDER BY cnt DESC;
```

## Key Insight
Daily NPI additions have **zero out-of-state contamination** when sourced from verified CA metro cities. This contrasts with `msv_verified` and `irs990` sources which carry significant contamination (428 total records across TX, NM, TN).