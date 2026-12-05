# GA Wellness/MLM Leads City Breakdown (Jul 20, 2026)

## Context
While Atlanta scout is **Offline**, ecosystem_central contains GA wellness/MLM leads that could inform cross-promo strategy if Atlanta comes online before Aug 15. **However, competitor event on Aug 15 (Women's Wellness & Wealth Expo & Retreat) blocks cross-promo regardless.**

## Verified Query
```sql
SELECT UPPER(location_city) as city, COUNT(*) as cnt FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA'
  AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
       OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
       OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%')
GROUP BY UPPER(location_city) ORDER BY cnt DESC;
```

## Results (Top 10 Cities)
| City | Wellness/MLM Leads |
|------|-------------------|
| Atlanta | 593 |
| Alpharetta | 195 |
| Roswell | 163 |
| Marietta | 134 |
| Decatur | 120 |
| Duluth | 88 |
| Dunwoody | 81 |
| Snellville | 78 |
| Sandy Springs | 58 |
| Johns Creek | 41 |

## Strategic Note
These leads represent the GA wellness/MLM target pool. For cross-promo to be viable:
1. Atlanta scout must come online (currently offline with 100 CA-contaminated leads)
2. No same-day competitor event blocking (Atlanta has competitor on Aug 15)
3. Minimum threshold of ≥10 wellness/MLM leads in target scout pipeline

Current status: **NOT VIABLE** due to offline scout + competitor event conflict.