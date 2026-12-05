# Cycle #190 -- FL Real Estate New Cities + Nutrition/Wellness Vertical Expansion

**Date:** 2026-08-08
**Deployed:** 10 leads (#1936-#1945)
**New total:** 639 leads across 6 verticals

## Part 1: FL Real Estate -- 5 New Cities

All 5 from `people_unified.lead` table (no emails/phones). Cities have ZERO prior deployments.

| # | Name | Brokerage | City |
|---|------|-----------|------|
| 1936 | Lugo | LPT REALTY LLC | Palm Coast |
| 1937 | Farber | DALTON WADE INC | Panama City |
| 1938 | Pichardo | SELECT REFERRAL REALTY LLC | Pembroke Pines |
| 1939 | Langford | COLDWELL BANKER RESIDENTIAL | Melbourne |
| 1940 | Martinez | EXPERIENCE PROPERTY MGMT GROUP | Cape Coral |

**Key finding:** The `lead` table in `people_unified` is accessible via bare `psql -d people_unified` (peer auth as successbrian). The `pipeline='real_estate'` filter returns ~5,025 agents across all FL cities. ALL entries have full_name (with brokerage in parens), city, state -- but NO email or phone columns.

**Deployed FL cities (14 total after #190):** Orlando, Miami, Tampa, Jacksonville, Fort Lauderdale, West Palm Beach, Sarasota, Naples, Boca Raton, North Venice, Palm Coast, Panama City, Pembroke Pines, Melbourne, Cape Coral.

## Part 2: Nutrition/Wellness Consultants -- New Sub-Vertical

Source: `oliabo_leads` table in `lead_scraper` database. Entry IDs in 3.7M+ range -- these are NOT the same as the low-ID (<2000) oliabo_leads entries.

Schema: id, first_name (NULL), last_name (NULL), email (present), phone (NULL), taxonomy_description (present).

| # | Business | Type | Email | Source |
|---|----------|------|-------|--------|
| 1941 | SDG Care | Wellness Consultant | hello@sdg.care | oliabo_leads #3785097 |
| 1942 | Sunbright Wellness | Wellness Coach | admin@sunbrightwellness.com | oliabo_leads #3787928 |
| 1943 | Healthy 4 Life Nutrition | Nutrition Consultant | dorothy@healthy4lifenutrition.com | oliabo_leads #3792031 |
| 1944 | Antonella Dewell | Nutrition Consultant | antonella@antonelladewell.com | oliabo_leads #3795205 |
| 1945 | Laura Nutrition | Nutrition Coach | laura@nutritionwithlaura.com | oliabo_leads #3797507 |

**Remaining fresh (4 for #191):** regeneratehealthmc.com (drace@), helpinghandnutrition.com (jana@), guthealthconnection.com (kim@), megmoretanutrition.com (meg@).

**Discovery query:**
```sql
SELECT id, email, taxonomy_description FROM oliabo_leads 
WHERE email IS NOT NULL AND email != '' 
AND (taxonomy_description ILIKE '%coach%' OR taxonomy_description ILIKE '%consultant%')
ORDER BY id;
```

## Grade C Pool -- Confirmed Non-Existent

Prior cycles (#188-#189) referenced "Grade C: untouched (6)" in oliabo_edina_leads. This was wrong.

```sql
SELECT grade, count(*) FROM oliabo_edina_leads GROUP BY grade;
-- A | 16
-- B | 43
-- No grade C entries exist.
```

The oliabo_edina_leads table (`people_unified`) has NO email, phone, profession, city, or state columns. Actual schema: id, first_name, last_name, full_name, role, organization, source_url, source_group, grade, notes.

## Competitive Intel -- Got Backup Comp Plan

Extracted from gotbackup.com OPPORTUNITY page:
- Price: $9.97/mo for 6TB storage + 6 separate accounts
- 75% payout allocation
- CAB (Customer Acquisition Bonus): 25% on 1st order
- Cycle Earnings + Cycle Match: 37% on both 1st order and residual
- Generations + Dynamic Compression: 25% on subsequent revenue
- Rank Pools: 9%
- Leadership: 4%
- 2% Club: 10 direct referrals = bonus pin

## Strategy #191

1. Harvest remaining 4 nutrition/wellness consultants
2. Psychology Today pages 13-16 re-rotation (browser scrape)
3. FL real estate enrichment pipeline -- email discovery (realtor.com scraping?)
4. Broader oliabo_leads taxonomy search for untapped professions
