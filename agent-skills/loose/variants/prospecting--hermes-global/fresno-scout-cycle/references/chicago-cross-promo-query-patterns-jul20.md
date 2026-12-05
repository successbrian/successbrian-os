# Chicago Cross-Promo Query Patterns (Jul 20, 2026)

## Verification Queries Added

### Chicago Leads in Fresno Pipeline
```sql
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND (p.city ILIKE '%chicago%' OR p.state = 'IL')
```

### Chicago Events (All Time)
```sql
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE (city ILIKE '%chicago%' OR state = 'IL') 
ORDER BY event_date
```

### Cross-City Contamination (CA Leads in Wrong Pipelines)
```sql
-- Atlanta pipeline with CA leads
SELECT COUNT(*) FROM people.pipelines pl 
JOIN people.people p ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_atlanta' AND p.state = 'CA'

-- Nashville pipeline with CA leads
SELECT COUNT(*) FROM people.pipelines pl 
JOIN people.people p ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_nashville' AND p.state = 'CA'

-- Chicago pipeline with CA leads
SELECT COUNT(*) FROM people.pipelines pl 
JOIN people.people p ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_chicago' AND p.state = 'CA'
```

### Aug 15 Events Across All Cities
```sql
SELECT event_name, city, state 
FROM people.events 
WHERE event_date = '2026-08-15'::date 
ORDER BY city
```

## Key Findings (Jul 20, 2026)

| Metric | Value | Significance |
|--------|-------|--------------|
| Chicago leads in Fresno pipeline | 7 | Legacy contamination, not actionable |
| Chicago event date | June 24, 2026 | **HISTORICAL** - no current cross-promo |
| Atlanta Aug 15 competitor event | Women's Wellness & Wealth Expo & Retreat | Blocks cross-promo |
| Chicago CA contamination | 2,294 | Same pattern as other scouts |

## Decision Logic for Cross-Promo

1. **Check event dates** — If event_date < today, no cross-promo (historical)
2. **Check competitor conflict** — Same-day events in other cities block cross-promo
3. **Check contamination** — High CA contamination in other scouts = no GA pipeline there
4. **Chicago-specific** — Event completed June 2026, no actionable leads remain