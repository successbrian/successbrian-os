# Chicago Event Intelligence - Jul 20, 2026

## Verification Query
```sql
SELECT event_name, event_date, city, state FROM people.events 
WHERE (city ILIKE '%chicago%' OR state = 'IL') 
ORDER BY event_date LIMIT 10;
```

## Results
Only ONE event exists in the system for Chicago:
- **Oliabo Chicago** — 2026-06-24 (June 24, 2026 - already passed)

## Contamination Check
Chicago contamination in oliabo_fresno pipeline: **7 records**

```sql
SELECT city, state, occupation FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' AND (p.state = 'IL' OR p.city ILIKE '%chicago%') 
LIMIT 10;
```

### Contamination Analysis
The IL records in oliabo_fresno are **geographic mislabelings**, not actual Chicago leads:
- All derive from `fresno_auto_route` entry_method
- Examples: Dentist/Clovis/IL, Nurse/Fresno/IL (city/state mismatched)
- **NOT viable for cross-promotion** - these are Fresno-area leads with incorrect state labeling

## Aug 15 Event Assessment
**No Chicago event exists on Aug 15, 2026.**

Cross-promo to Chicago: **NOT VIABLE** - no concurrent event.

## Recommendation
- Focus on Fresno pipeline clean-up (remove geographic mislabelings)
- These 7 records should be migrated to correct state or removed
- Chicago is NOT a cross-promo opportunity for Dream Big Fresno (Aug 15)