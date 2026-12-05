# Ecosystem Central Fresno Metro City Breakdown (Verified Jul 20, 2026)

## Fresno Metro Distribution (6 cities)

| City | Count | Notes |
|------|-------|-------|
| Fresno | 156 | Largest concentration |
| Visalia | 126 | Second largest |
| Madera | 55 | |
| Clovis | 36 | |
| Hanford | 11 | |
| Tulare | 8 | |
| **Total** | **392** | All with phone numbers |

## Contact Info Quality

**Email addresses**: ONLY institutional NPI provider emails
- `pbafuma53366@direct.garnethealth.org` (garnethealth.org)
- `tahir-yaqub@atwatermedical.e-mdsdirect.com` (e-mdsdirect.com)
- `abacon56098@direct.valleymed.org` (valleymed.org)
- `vyt@boswell.emadirect.md` (emadirect.md)

## Query Pattern
```sql
SELECT location_city, COUNT(*) 
FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_city) IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD') 
AND UPPER(location_state) = 'CA' 
GROUP BY location_city 
ORDER BY COUNT(*) DESC;
```

## Enrichment Priority
1. **High-score prospects (people_unified)** - 144 leads with verified emails, score >= 70
2. **Phone-to-email enrichment** - 390 phone-only leads in Fresno metro
3. **Phone-based outreach** - All 392 Fresno metro leads available via phone