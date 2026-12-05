# Cross-Source Contamination Patterns — Fresno Scout (Jul 20, 2026)

## Discovery

The `lead_scraper.oliabo_leads` table contains **cross-source contamination** where leads from one city scout's sources appear in another scout's territory database.

## Verified Contamination

| Source | Fresno Metro | Non-Fresno | Total |
|--------|--------------|------------|-------|
| nashville_search | 457 | 248 | 705 |
| npi_chicago | 1 | 0 | 1 |
| echovita_fresno | 4 | 0 | 4 |

**Note:** nashville_search total is 705, with 457 in Fresno metro cities (Fresno, Clovis, Madera, etc.) and 248 in non-Fresno locations.

## Detection Query

```sql
-- Check cross-source contamination in Fresno territory
SELECT source, COUNT(*) as cnt
FROM lead_scraper.oliabo_leads
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
GROUP BY source
ORDER BY cnt DESC;

-- Verify total per source
SELECT source, COUNT(*) as total
FROM lead_scraper.oliabo_leads
WHERE source = 'nashville_search'
GROUP BY source;
```

## Impact on Cross-Promo

Cross-source leads in ecosystem_central should NOT be counted for:
- GA wellness/MLM cross-promo to Atlanta (0 found)
- TN wellness/MLM cross-promo to Nashville (verified separately)

Always query the `people_unified.people` + `people.pipelines` database for cross-promo calculations, not ecosystem_central.