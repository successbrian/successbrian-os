# GA Wellness/MLM Lead City Breakdown — Executed July 20, 2026

## Summary
Total GA wellness/MLM leads in ecosystem_central: **1,668**

## City-by-City Breakdown (Top 10)

| City | Count |
|------|-------|
| Atlanta | 592 (547 + 45) |
| Alpharetta | 177 |
| Roswell | 154 |
| Marietta | 127 |
| Decatur | 114 |
| Duluth | 86 |
| Snellville | 78 |
| Dunwoody | 71 |
| Sandy Springs | 57 |

## Execution Note (Jul 20, 2026)

Query verified via direct PostgreSQL:
```sql
SELECT location_city, COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_state) = 'GA' 
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' 
OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%' 
OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%') 
GROUP BY location_city ORDER BY COUNT(*) DESC;
```

## Notes

- Query uses `notes` column (NOT `occupation`) for wellness/MLM keywords
- Cities stored in mixed-case - both `Atlanta` and `atlanta` present
- Data sourced from `lead_scraper.oliabo_leads` table in ecosystem_central
- These leads exist but cross-promo BLOCKED by same-day competitor event on Aug 15

## Cross-Promo Status

**Not viable** - Atlanta's Women's Wellness & Wealth Expo & Retreat on Aug 15 conflicts with Dream Big Fresno.

**Contamination in oliabo_fresno pipeline**: GA leads = 1 (non-wellness/MLM Registered Nurse).