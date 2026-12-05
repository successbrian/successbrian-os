# Out-of-State Contamination Breakdown — July 19, 2026 Verified

## Summary
Total out-of-state contamination: **428 records** across Fresno pipeline.

## By Source
| Source | Count | States Contaminated | Notes |
|--------|-------|---------------------|-------|
| irs990 | 274 | TX, NM, OH, PA, SD | Healthcare organizations with national reach |
| thatsthem_relative | 58 | NM, TX, OH | Phone-verified leads mislabeled |
| thatsthem_split | 36 | NM, TX | Split variant contamination |
| msv_verified | 24 | TN | Minimal (0.035% of source) — see msv-verified-source-analysis-jul19.md |
| unified_agents|co_dora_roster | 9 | Colorado Florida variant |
| unified_agents|fl_dbpr | 8 | Florida variant |
| fl_agents | 7 | Florida |
| npi_chicago | 5 | Illinois |
| npi_chicago_plainfield | 1 | Illinois |
| npi_nashville_Physician Assistant, Medical | 1 | Tennessee |
| npi_chicago_fresno | 1 | Illinois |
| npi_atlanta_suburb | 1 | Georgia |

## Remediation Priority
1. irs990 (274) — highest priority for cleanup
2. thatsthem_relative (58) — medium priority
3. thatsthem_split (36) — medium priority

## Query Example
```sql
SELECT source, COUNT(*) as cnt 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND p.state IS NOT NULL 
AND UPPER(p.state) NOT IN ('CA', 'CA.')
GROUP BY source
ORDER BY cnt DESC;
```

## Cross-Promotion Opportunity
Atlanta scout (`oliabo-atlanta`) has **0 leads** in pipeline. GA records in Fresno pipeline (1 Clovis, Registered Nurse found in aug15-events query) could be cross-promoted to Dream Big Fresno vs. attending the Women's Wellness & Wealth Expo that has no listed speaker.