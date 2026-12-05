# Ecosystem Central Schema — Fresno Metro Leads (Updated Jul 20, 2026)

## Key Discovery
The `oliabo_leads` table in ecosystem_central uses **location_city** and **location_state** for geographic filtering, NOT `city` and `state`.

## Critical: City Names Are UPPERCASE
Queries must use UPPERCASE city names to match the data. The column stores values like `FRESNO`, `CLOVIS`, etc.

```sql
-- CORRECT - UPPERCASE city names
SELECT COUNT(*) 
FROM lead_scraper.oliabo_leads 
WHERE location_city IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD');

-- Returns 392 leads (Jul 20, 2026)
```

## Column Names
| Column | Type | Usage |
|--------|------|-------|
| location_city | text | City filtering (UPPERCASE values) |
| location_state | text | State filtering (UPPERCASE values) |
| full_name | text | Contact name |
| phone | text | Phone number (NPI-sourced) |
| email | text | Usually empty/null for Fresno metro |

## Fresno Metro Distribution (Jul 20, 2026)
| location_city | count |
|---------------|-------|
| FRESNO | 156 |
| (combined with other cities) | 236 |
| **Total** | **392 leads** |

## Email Quality Warning
All 392 leads are phone-only. The `email ~ '@'` filter only returns institutional NPI provider emails:
- garnethealth.org
- e-mdsdirect.com  
- valleymed.org
- emadirect.md

**Do NOT use email presence as outreach readiness signal** — these are not personal contact emails.