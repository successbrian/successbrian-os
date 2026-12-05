# Ecosystem Central Fresno Metro Query — Verified Jul 20, 2026

## Verified Query Pattern

```sql
-- Ecosystem central Fresno metro leads (phone-only enrichment target)
-- Uses location_city/location_state columns (NOT city/state)
SELECT 
  COUNT(*) as total,
  COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
  COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone
FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_city) IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD')
  AND UPPER(location_state) = 'CA';
```

## Verified Results (Jul 20, 2026)

| Metric | Count |
|--------|-------|
| Total | 392 |
| With Email | 2 |
| With Phone | 392 |
| Phone-Only | 390 |

## Email Quality Warning

All emails returned are institutional NPI provider emails:
- `pbafuma53366@direct.garnethealth.org` (garnethealth.org)
- `tahir-yaqub@atwatermedical.e-mdsdirect.com` (emdsdirect.com)
- `abacon56098@direct.valleymed.org` (valleymed.org)
- `vyt@boswell.emadirect.md` (emadirect.md)

**Do NOT use email presence as outreach readiness signal** — these are not personal contact emails.

## Table Schema Notes

The `lead_scraper.oliabo_leads` table uses `location_city` and `location_state`, NOT `city` and `state`. Queries on `city`/`state` return 0 rows.