---
title: Verified MLM Query Patterns (Jul 20, 2026)
date: 2026-07-20
author: oliabo-fresno autonomous cycle
---

# Verified MLM Query Patterns for Fresno Scout

## Complete MLM Consultant Query (Confirmed 8 leads)

```sql
SELECT COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) IN ('CA') 
  AND (
    p.occupation ILIKE '%arbonne%' OR 
    p.occupation ILIKE '%norwex%' OR 
    p.occupation ILIKE '%scentsy%' OR 
    p.occupation ILIKE '%pampered%' OR 
    p.occupation ILIKE '%plexus%' OR 
    p.occupation ILIKE '%itworks%' OR 
    p.occupation ILIKE '%herbalife%' OR 
    p.occupation ILIKE '%dottera%' OR 
    p.occupation ILIKE '%evoo%' OR 
    p.occupation ILIKE '%flex%' OR 
    p.occupation ILIKE '%mlm%' OR 
    p.occupation ILIKE '%network%'
  )
```

## Sample Results (CA, Fresno)

| occupation | city |
|------------|------|
| Arbonne Independent Consultant | Fresno |
| Norwex Independent Consultant | Fresno |
| Scentsy Independent Lead Consultant | Fresno |
| Norwex Independent Sales Consultant | Fresno |
| Scentsy Consultant | Fresno |
| Arbonne Consultant | Fresno |
| Herbalife Independent Distributor | Fresno |

## Ecosystem Central Fresno Metro Query (location_city + location_state columns)

```sql
SELECT 
  COUNT(*) as total,
  COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
  COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone
FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_city) IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD')
  AND UPPER(location_state) = 'CA'
```

**Verified Jul 20, 2026:** 392 leads, 390 phone-only, 2 with email, source = `fresno_search`.