# Cross-City Scout Contamination - Verified Jul 25, 2026

## Status Summary

All cross-city scouts are **REGISTERED but OFFLINE** for their target states. Every pipeline contains CA-contaminated leads that belong to Fresno metro operations.

| Scout | Database | Target State Leads | CA Leads | Contamination % |
|-------|----------|-------------------|----------|-----------------|
| oliabo-atlanta | people_unified | 0 GA | 100 CA | 100% |
| oliabo-nashville | people_unified | 0 TN | 705 CA | 100% |
| oliabo-chicago | people_unified | 0 IL | 2,328 CA | 100% |

## Detection Query

```sql
-- Check pipeline state distribution
SELECT p.state, COUNT(*) 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline LIKE 'oliabo_%'
GROUP BY p.state
ORDER BY COUNT(*) DESC;

-- Check ecosystem_central contamination sources
SELECT source, COUNT(*) 
FROM lead_scraper.oliabo_leads 
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
GROUP BY source 
ORDER BY COUNT(*) DESC;
```

## Remediation Strategy

1. **Do NOT use cross-promo** - Same-day competitor in Atlanta (Aug 15) + no GA leads
2. **Focus on local Fresno outreach** - Use phone-based contact for 4,776 verified leads
3. **Run enrichment pipeline** - Convert phone-only to email-ready contacts

## Contaminated Sources to Filter Out

When querying for Fresno metro leads, exclude these contamination sources:
- `npi_fresno_chicago`
- `npi_atlanta_discovery`
- `nashville_search`
- `atlanta_search`
- `npi_chicago`
- `mlm_consultant_chicago`
- `wellness_business_chicago`
- `searxng_atlanta_search`