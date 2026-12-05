# Fresno Scout — Cycle Configuration Update (Jul 20, 2026)

## Current Verified Metrics
| Metric | Value |
|--------|-------|
| **Total leads** | **137,504** |
| **Email-verified (CA)** | **77,065** (56.0%) |
| **Null scores** | **21,072** |
| **Wellness/Fitness/Health/Nutrition leads (CA)** | **1,784** |
| **MLM consultants (CA)** | **8** |

## Lead Source Distribution
1. msv_verified: 87,458
2. npi_fresno_metro: 24,550
3. fresno_search: 11,530
4. irs990: 3,751
5. npi_visalia: 1,809
6. wellness_fresno: 1,723
7. npi_clovis: 1,429
8. thatsthem_relative: 1,052
9. npi_madera: 974
10. npi_hanford: 699

**Source diversity:** 14 sources (significant improvement from 2 on Jul 19)

## Cross-City Event Conflict (Aug 15, 2026)
- **Dream Big Fresno** — Fresno, CA (target event)
- **Women's Wellness & Wealth Expo & Retreat** — Atlanta, GA (competitor event)

## Wellness Leads Query (Verified Working)
```sql
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND UPPER(p.state) = 'CA' 
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' 
     OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%' 
     OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%');
```

## Fleet Status (Current)
- Total agents: 17
- Active agents: 10
- Stale agents: 3
- Offline agents: 4

## Report Delivery Status
- **altair**: ✅ sent=true (both orchestrators reachable)
- **meghan-alpha**: ✅ sent=true