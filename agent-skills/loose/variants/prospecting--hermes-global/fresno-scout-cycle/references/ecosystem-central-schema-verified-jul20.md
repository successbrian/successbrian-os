# Ecosystem Central Schema — Fresno Leads (Jul 20, 2026)

## Table: lead_scraper.oliabo_leads

The `oliabo_leads` table in ecosystem_central uses **location_city** and **location_state** for geographic filtering, NOT `city` and `state`.

### Working Geographic Query
```sql
-- CORRECT
SELECT COUNT(*) 
FROM lead_scraper.oliabo_leads 
WHERE location_city IN ('Fresno','Clovis','Madera','Visalia','Tulare','Hanford');

-- Returns 14,105 leads (as of Jul 20, 2026)
```

### Column Names Discovery
```sql
\d lead_scraper.oliabo_leads

-- Key columns:
-- location_city (text) — use for city filtering
-- location_state (text) — use for state filtering
-- full_name (text) — contact name
-- phone (text) — phone number (NPI-sourced)
-- email (text) — empty/null for all Fresno metro records
```

### Fresno Metro Distribution
| location_city | count |
|---------------|-------|
| Fresno | 5,352 |
| Visalia | 2,996 |
| Clovis | 2,438 |
| Madera | 1,402 |
| Hanford | 1,109 |
| Tulare | 808 |

**Total: 14,105 leads** (all phone-only, zero with email addresses)