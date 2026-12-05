## Cross-City Scout Status Verification (Jul 26, 2026)

### Query Pattern
Use this SQL to verify cross-city scout status in ecosystem_central:

```sql
-- Count leads by state
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE UPPER(location_state) = 'TN';  -- Nashville
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE UPPER(location_state) = 'GA';  -- Atlanta
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE UPPER(location_state) = 'IL';  -- Chicago

-- Wellness/MLM keywords
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE UPPER(location_state) = 'GA' AND (
  notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' OR 
  notes ILIKE '%nutrition%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
```

### Verified Results
| Scout | Hub Status | Target Leads | Wellness/MLM | Aug 15 Event |
|-------|------------|--------------|--------------|--------------|
| oliabo-nashville | NOT REGISTERED | 1,702 TN | 575 | None |
| oliabo-atlanta | NOT REGISTERED | 2,695 GA | 1,610 | Women's Wellness & Wealth Expo & Retreat (COMPETITOR) |
| oliabo-chicago | NOT REGISTERED | 0 IL | 0 | None (Jun 24 historical event) |

### Cross-Promo Decision Logic
1. If scout is NOT REGISTERED → NOT VIABLE
2. If no event on target date → NOT VIABLE
3. If same-day competitor event → BLOCKED (Atlanta blocks cross-promo due to Aug 15 conflict)