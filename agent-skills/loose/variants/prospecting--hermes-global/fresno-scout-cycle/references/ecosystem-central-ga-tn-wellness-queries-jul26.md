# Ecosystem Central GA/TN Wellness Queries (Verified Jul 26, 2026)

## GA Wellness/MLM Leads Query
```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE location_state = 'GA' 
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' 
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
```

**Result:** 1,610 GA leads with wellness/MLM keywords

## TN Wellness Leads Query
```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE location_state = 'TN' 
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' 
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
```

**Result:** 563 TN leads with wellness/MLM keywords

## Cross-Promo Assessment (Jul 26, 2026)
- GA ecosystem leads: 1,610 wellness/MLM — **NOT VIABLE for cross-promo**
  - oliabo-atlanta scout NOT REGISTERED on hub
  - Women's Wellness & Wealth Expo & Retreat (Atlanta, Aug 15) is **same-day competitor** to Dream Big Fresno

- TN ecosystem leads: 563 wellness/MLM — **NOT VIABLE for cross-promo**
  - oliabo-nashville scout NOT REGISTERED on hub
  - Last Nashville event: Jun 26, 2026 (Brentwood TN) — no Aug 15 event

## Fresno Metro Query (Ecosystem)
```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE LOWER(location_city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford') 
AND UPPER(location_state) = 'CA';
```

**Result:** 392 Fresno metro leads in ecosystem_central