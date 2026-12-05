# Contamination by Source — Jul 14, 2026 Cycle

**Purpose:** Identify which lead sources contribute most to cross-city contamination  
**Use case:** Prioritize cleanup efforts, tune NPI filtering, understand data quality per source

## Query Pattern

```sql
SELECT source, COUNT(*) as cnt 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND LOWER(p.city) NOT IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND p.state = 'CA'
GROUP BY source 
ORDER BY cnt DESC;
```

## Results (Jul 14, 2026)

| Source | Contaminated Records | Notes |
|--------|---------------------|-------|
| npi_fresno | 683 | NPI loose city filtering — largest contributor |
| fresno_search | 348 | General search contamination |
| npi_visalia | 264 | Geographic overlap with Visalia radius |
| npi_hanford | 132 | Geographic overlap with Hanford radius |
| npi_madera | 110 | Geographic overlap with Madera radius |
| npi_clovis | 102 | Geographic overlap with Clovis radius |
| npi_tulare | 76 | Geographic overlap with Tulare radius |

**Total:** 1,713 CA records outside Fresno metro territory

## Analysis

1. **NPI sources dominate contamination** (total 1,567 records, ~91% of contaminated)
2. **Primary cause:** NPI Registry API city filter is loose for large taxonomies
3. **Geographic overlap:** Cities like Porterville, Chowchilla, Selma fall within NPI city queries but outside 75-mile Fresno radius

## Remediation Priority

| Priority | Action |
|----------|--------|
| 1 | Add distance verification when inserting NPI leads |
| 2 | Re-label `fresno_search` contamination to correct city scouts (if applicable) |
| 3 | Consider leaving CA contamination in pipeline — still valuable for wellness prospecting |

## Related References

- `references/contamination-detection-case-insensitive.md` — Case-insensitive query pattern
- `references/contamination-breakdown-jul14.md` — Contamination by city/state
- `references/npi-metro-survey-jul15.md` — NPI query technique with proper filtering