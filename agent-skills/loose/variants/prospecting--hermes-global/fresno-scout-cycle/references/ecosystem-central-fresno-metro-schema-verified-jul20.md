# Ecosystem Central Fresno Metro Schema Verification (Jul 20, 2026)

## Verified Query Pattern

The `lead_scraper.oliabo_leads` table requires **exact case matching** for location_city and location_state:

```sql
-- CORRECT: Uses location_city/location_state with exact case
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE location_state = 'CA' AND location_city IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD');

-- WRONG: UPPER() function fails because data is already uppercase
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'CA' AND UPPER(location_city) IN ('FRESNO',...);
```

## Verified Counts (Jul 20, 2026)

| Metric | Count |
|--------|-------|
| Fresno metro total (people_unified) | 137,504 |
| Fresno metro CA-leads (people_unified) | 137,043 |
| Ecosystem central Fresno metro | 392 |
| With phone | 392 |
| With email | 2 (institutional only) |

## Email Quality Warning

Both emails found are institutional NPI provider emails:
- `abacon56098@direct.valleymed.org` (valleymed.org)
- `vyt@boswell.emadirect.md` (emadirect.md)

**Do NOT use email presence as outreach readiness signal** — these are NOT personal contact emails.

## City Distribution (All CA)

| City | Count |
|------|-------|
| FRESNO | 156 |
| VISALIA | 126 |
| MADERA | 55 |
| CLOVIS | 36 |
| PORTERVILLE | 14 |
| HANFORD | 11 |
| TULARE | 8 |