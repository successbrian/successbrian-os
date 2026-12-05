# GA Contamination in Fresno Pipeline - Cross-Promo Threshold Verification (Jul 20, 2026)

## Key Finding
**Only 1 Georgia lead exists in the oliabo_fresno pipeline** — and it's a Registered Nurse, NOT a wellness/MLM professional.

## Verification Query
```sql
SELECT p.state, p.occupation, COUNT(*) as cnt
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
  AND UPPER(p.state) = 'GA'
GROUP BY p.state, p.occupation;
```

## Result
| State | Occupation | Count |
|-------|------------|-------|
| GA | Registered Nurse | 1 |

## Cross-Promo Threshold Check
- **Required threshold**: ≥10 wellness/fitness/MLM leads in target state for viable cross-promo
- **GA wellness/MLM leads in oliabo_fresno**: 0
- **GA total leads in oliabo_fresno**: 1 (non-relevant occupation)

## Strategic Implication
Despite Atlanta having 1,663 GA wellness/MLM records in ecosystem_central, the oliabo_fresno pipeline has effectively zero GA cross-promo candidates. Cross-promo to Atlanta via contamination path is NOT viable.

## Ecosystem Central GA Wellness Intel
For future cross-promo planning, GA wellness/MLM leads exist in ecosystem_central but require Atlanta scout activation:
- Query: `SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE UPPER(location_state) = 'GA' AND notes ILIKE ANY(ARRAY['%wellness%','%fitness%','%mlm%','%network%','%arbonne%'])`
- Count: 1,663 records available