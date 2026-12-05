# Ecosystem Central GA Wellness/MLM Intel - Jul 27, 2026

## Key Distinction

GA wellness/MLM leads exist in TWO separate datasets:
1. `people_unified.people.pipelines` — oliabo_atlanta pipeline has 0 GA leads (all 100 are CA)
2. `ecosystem_central.lead_scraper.oliabo_leads` — 1,704 GA wellness/MLM leads (separate from pipeline)

## Ecosystem Central GA Breakdown

| Metric | Count |
|--------|-------|
| GA total leads | 2,795 |
| GA wellness keywords | 1,186 |
| GA fitness keywords | 155 |
| GA health keywords | 536 |
| GA nutrition keywords | 334 |
| GA MLM keywords | 19 |
| GA network keywords | 11 |
| GA wellness/MLM total (deduped) | ~1,704 |
| GA leads with verified emails | 575 |

## Email Coverage Analysis

Email coverage on GA wellness/MLM leads: 575/1,704 = **33.7%**

This is below the 50% threshold for viable cross-promo.

## Cross-Promo Implications

The ecosystem_central GA leads are **not actionable via cross-promo** because:
1. They are not in the `oliabo_atlanta` pipeline
2. The `oliabo-atlanta` scout is NOT REGISTERED on the A2A hub
3. These leads would need separate outreach channels (phone, direct email, etc.)

## Query Pattern

```sql
-- Total GA wellness/MLM in ecosystem_central
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_state) = 'GA' 
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' 
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%mlm%');

-- Email coverage
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_state) = 'GA' 
AND email IS NOT NULL AND email != '' AND email ~ '@[a-zA-Z0-9]';
```

## Recommendation

Until Atlanta scout is registered on hub and GA leads are imported to oliabo_atlanta pipeline, focus on Fresno-only targeting. The ecosystem_central GA leads require separate enrichment strategy.