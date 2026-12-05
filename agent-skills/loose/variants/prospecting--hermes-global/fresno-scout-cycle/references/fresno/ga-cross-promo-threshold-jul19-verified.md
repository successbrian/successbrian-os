# GA Cross-Promo Threshold Verification - July 19, 2026 Cycle

## Threshold Rule Recap
Cross-promotion only viable when contaminated state has:
- ≥10 wellness/fitness/MLM leads
- ≥50% email coverage for those leads

## GA Leads in Fresno Pipeline - Verification

### Total GA Count
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA';
```
**Result:** 1 (Kasey Swafford-Forrest, Registered Nurse, Clovis GA)

### GA Wellness/Fitness/MLM Query
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA'
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%'
     OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%'
     OR p.occupation ILIKE '%mlm%' OR p.occupation ILIKE '%network marketing%');
```
**Result:** 0

## Decision Matrix

| Metric | Value | Threshold | Viable? |\n|--------|-------|-----------|---------|\n| GA total leads in Fresno | 1 | N/A | Low yield |\n| GA wellness/fitness/MLM | 0 | ≥10 required | ❌ No |\n| Atlanta scout status | offline | Active required | ❌ No |\n| Atlanta pipeline | 0 | ≥10 required | ❌ No |\n\n## Recommendation
**Cross-promo NOT initiated.** While Atlanta scout is offline and GA has 1 record in Fresno pipeline, the record is healthcare-focused (Registered Nurse) not wellness/MLM. The contamination threshold for cross-promo (<10 leads) is not met.

## A2A Reporting
The autonomous cycle correctly reports:
- `ga_wellness_leads: 0` to confirm threshold NOT met
- `atlanta_scout_status.status: offline` to signal opportunity exists
- `atlanta_scout_status.ga_leads_in_fresno: 1` for awareness

Orchestrators can use these fields to assess cross-promo viability without re-querying.