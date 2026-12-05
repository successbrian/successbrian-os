# Chicago Contamination Analysis — Geographic Mislabeling Pattern

## Key Finding (Verified Jul 20, 2026)

The 7 IL records in the Fresno pipeline are **geographic mislabelings**, NOT actual Chicago metropolitan leads.

## Mislabeling Details

| City | State | Occupation | Notes |
|------|-------|------------|-------|
| Fresno | IL | Nurse Practitioner, Family | Small town in Illinois (pop ~3,000) named Fresno - data error |
| Fresno | IL | Podiatrist | Same |
| Clovis | IL | Dentist | Small town in Illinois - data error |

## Distinction: Geographic Mislabeling vs. Competitor Contamination

| Pattern | Geographic Mislabel | Competitor Contamination |
|---------|---------------------|------------------------|
| City name | Matches Fresno metro (Fresno, Clovis) | Any city in competitor state |
| State | Different state (IL, NM, TX, etc.) | Competitor state (GA, IL for Chicago) |
| Action | Investigate NPI/API errors | Cross-promo evaluation |
| Threshold impact | DOES NOT count for cross-promo | Counts for cross-promo |

## Cross-Promo Implication

**IL contamination = 0 for cross-promo evaluation** because:
1. These are small Illinois towns with ~3,000 population each
2. They share names with CA Fresno/Clovis but are NOT Chicago metro
3. No wellness/MLM occupations (only general healthcare)
4. Not viable market to target for August 15 cross-promo

## Query Pattern to Detect Mislabeling

```sql
-- Find geographic mislabelings (same city name, different state)
SELECT p.city, p.state, p.occupation, COUNT(*)
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
  AND p.city IN (SELECT DISTINCT city FROM people.people WHERE UPPER(state) = 'CA')
  AND UPPER(p.state) != 'CA'
GROUP BY p.city, p.state, p.occupation;
```

This pattern catches Fresno/CA → Fresno/IL type errors for data quality remediation.