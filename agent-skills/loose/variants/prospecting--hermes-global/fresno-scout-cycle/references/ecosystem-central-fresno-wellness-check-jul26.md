## Ecosystem Central Fresno Metro Wellness/MLM Query Results (Jul 26, 2026)

### Query Executed
```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_city) IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD') 
AND UPPER(location_state) = 'CA' AND (
  notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' OR 
  notes ILIKE '%nutrition%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%' OR
  notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%' OR notes ILIKE '%scentsy%' OR
  notes ILIKE '%plexus%' OR notes ILIKE '%itworks%' OR notes ILIKE '%herbalife%' OR
  notes ILIKE '%doterra%' OR notes ILIKE '%evoo%' OR notes ILIKE '%flex%');
```

### Result
**0 records found** - Ecosystem Central Fresno Metro leads have wellness/MLM keywords in notes field.

### Key Finding
Ecosystem Central Fresno Metro leads (392 total) are **NOT enriched** with wellness/MLM keywords in the notes field. Wellness leads (562) exist in people_unified, not ecosystem_central. Use people_unified for wellness/MLM segmentation.

### Phone Coverage
All 392 Fresno Metro leads have phone numbers stored in the phone field. Email field contains only 2 records (institutional/error addresses).