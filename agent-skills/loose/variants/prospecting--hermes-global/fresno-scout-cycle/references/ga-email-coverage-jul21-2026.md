# GA Wellness/MLM Email Coverage - Jul 21, 2026 Pattern

**Issue:** GA wellness/MLM leads in ecosystem_central show low email coverage (17%) when excluding institutional/placeholder values.

## Query Pattern

```sql
-- GA wellness/MLM total count
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA'
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
     OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');

-- GA wellness/MLM with VALID emails
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA' AND email IS NOT NULL AND email != '' AND email != 'email_needed'
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
     OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
```

## Jul 21, 2026 Results

| Metric | Value |
|--------|-------|
| GA wellness/MLM total | 1,668 |
| GA wellness/MLM with valid emails | 282 |
| Email coverage rate | 17% |

## Key Finding

Many GA records have `email_needed` placeholder value or lack emails entirely. The earlier-reported 846 email count included these placeholders. **Always filter with `email != 'email_needed'`** to get actionable email coverage.

## Affected Cities

Atlanta (553 total, 120 with valid emails), Alpharetta (177 total, 14 with valid emails), Roswell (154 total, 14 with valid emails), Marietta (127 total, 17 with valid emails).