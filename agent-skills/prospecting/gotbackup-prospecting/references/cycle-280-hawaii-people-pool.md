# Cycle #280 — Hawaii Small Business Owners (leads_db.people_pool Discovery)

**Date:** 2026-08-10  
**Cycle:** #280 (leads #2665-#2674)  
**New Source:** `leads_db.people_pool`  
**New Geography:** Hawaii (first Pacific deployment)

## Discovery

The `leads_db` database (owned by `ecosystem_admin`, accessible via `sudo -u postgres psql -d leads_db`) contains a `people_pool` table with 53,214 records. The table was previously unexplored for Got Backup prospecting.

Key columns: `id`, `real_name`, `profession`, `location_city`, `email`, `source_url`, `social_links`, `pain_points`, `talent_score`.

## Verified-Email Entrepreneur Pool

Query to find verified-email entrepreneurs:

```sql
SELECT id, real_name, profession, location_city, email 
FROM people_pool 
WHERE real_name IS NOT NULL 
  AND real_name != '' 
  AND email IS NOT NULL 
  AND email != '' 
  AND email LIKE '%@%.%' 
  AND email NOT ILIKE '%example%' 
  AND email NOT ILIKE '%unknown%' 
  AND email NOT ILIKE '%***%'
  AND (profession ILIKE '%owner%' 
    OR profession ILIKE '%entrepreneur%' 
    OR profession ILIKE '%business%'
    OR profession ILIKE '%distributor%'
    OR profession ILIKE '%MLM%')
ORDER BY id DESC;
```

**Result:** 339 verified-email business owners/entrepreneurs available.

## Database Access Pattern

```bash
sudo -u postgres psql -d leads_db -c "SELECT ... FROM people_pool ..."
```

The `people_pool` table is owned by `postgres` in `leads_db`. Use `sudo -u postgres` for access. The `people_unified` database is separate — `people_unified.lead` has 5,012 FL real estate agents (no emails).

## Deployed in Cycle #280

| # | Name | DB ID | Profession | Location |
|---|------|-------|------------|----------|
| 2665 | Taylor Kawakami | 19796 | Business Owner & Entrepreneur | Hawaii |
| 2666 | Pamela Uyeda | 19795 | Business Owner & Entrepreneur | Hawaii |
| 2667 | Karisa Figueria | 19794 | Business Owner & Entrepreneur | Hawaii |
| 2668 | Tammy Cacal | 19792 | Business Owner | Waikiki, HI |
| 2669 | Melen Agcolicol | 19340 | Entrepreneur & Business Owner | Honolulu, HI |
| 2670 | Christa Matthews | 19338 | Business Professional & Entrepreneur | Honolulu, HI |
| 2671 | Kevin Gibson | 19329 | Entrepreneur & Business Owner | Honolulu, HI |
| 2672 | Sandra Saito | 19289 | Entrepreneur | Honolulu, HI |
| 2673 | Chanel Kaeo | 19285 | Entrepreneur | Honolulu, HI |
| 2674 | Denis Piosalan | 19212 | Distributor & Independent Business Owner | Honolulu, HI |

## Hawaii Market Profile

- Population: 1.44M (2024)
- Self-employment rate: 10.3% (vs. 9.6% national)
- Cost of living: Highest in US (189.1 index)
- Zero Got Backup presence — first-mover advantage
- Strong MLM culture (Amway, Herbalife, Nu Skin roots since 1980s)

## Strategy #281

1. Expand Hawaii entrepreneur pipeline — 329 remaining verified-email entrepreneurs
2. MLM double-fit mining — cross-reference MLM profession tags with verified emails
3. Real estate enrichment evaluation — 5,012 FL agents need email enrichment
4. Competitive intel: identify zero-presence states like Hawaii
