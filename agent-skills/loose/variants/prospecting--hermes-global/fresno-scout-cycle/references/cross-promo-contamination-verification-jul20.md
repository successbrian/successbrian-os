# Cross-City Contamination Verification — Jul 20, 2026

## Procedure for Cross-Promo Threshold Validation

When checking cross-city contamination for cross-promo viability, use BOTH state check AND occupation check.

### GA Contamination in oliabo_fresno Query
```sql
-- State filter (initial check)
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA';

-- Result: 1 lead (Registered Nurse, Clovis, GA)
```

```sql
-- Occupation filter (cross-promo threshold check)
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'GA'
  AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%'
       OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%'
       OR p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%'
       OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%mlm%');

-- Result: 0 wellness/MLM leads
```

## Cross-Promo Threshold Rules

| Condition | Threshold | Result |
|-----------|-----------|--------|
| Scout status | Must be active | oliabo-atlanta = offline |
| Event conflict | No same-day competitor | Atlanta has Women's Wellness & Wealth Expo (Aug 15) |
| Contamination wellness/MLM leads | ≥10 | GA = 0 (below threshold) |

**VERDICT: NOT VIABLE** — Multiple disqualifying factors.

## Ecosystem Central GA Wellness/MLM Query (when Atlanta scout is offline)

```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA'
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
     OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');

-- Result: 1,663 GA wellness/MLM records available
```

**Note:** Use `notes` column, NOT `occupation`, when querying ecosystem_central.