# Ecosystem Central Fresno Metro Enrichment (Jul 20, 2026)

## Query Pattern (Verified)

```sql
-- ecosystem_central: Fresno metro leads (phone-only enrichment target)
-- USE location_city/location_state columns (NOT city/state)
SELECT 
  COUNT(*) as total,
  COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '' AND LENGTH(TRIM(email)) > 5) as with_email,
  COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone
FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_city) IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD')
  AND UPPER(location_state) = 'CA';
```

## Verified Results (Jul 20, 2026)

| Metric | Count | Notes |
|--------|-------|-------|
| Total | 392 | Fresno metro (6 cities) |
| With Email | 2 | Verified email addresses |
| With Phone | 392 | All phone-available |
| Source | fresno_search | Single source |

## Enrichment Opportunity

- **Primary Target:** 113 people_unified high-score (≥70) CA leads with verified emails
- **Secondary Target:** 390 ecosystem_central phone-only Fresno metro leads
- **Strategy:** Phone-to-email enrichment via ecosystem_central leads

## Cross-Contamination Check

| Entry Method | CA Count | OOS Count |
|--------------|----------|-----------|
| fresno_auto_route | 67,502 | 461 |
| fresno_campaign_routing | 16,604 | 0 |
| (null/empty) | ~53,065 | 45 |
| fresno_npi_metro | 0 | 0 | **NOT IN PRODUCTION** |

**Key Finding:** `fresno_npi_metro` entry_method does not exist in current pipeline table. The original doc reference showing 13,387 leads was stale.