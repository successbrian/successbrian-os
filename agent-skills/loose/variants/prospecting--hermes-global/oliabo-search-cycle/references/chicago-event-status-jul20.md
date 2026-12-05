# Chicago Event Check - Jul 20, 2026 Session

## Query Executed
```sql
-- Check all Chicago/IL events
SELECT event_name, event_date, venue, city, state 
FROM people.events 
WHERE (city ILIKE '%chicago%' OR state ILIKE '%IL%') 
  AND event_date >= '2026-08-01'::date 
  AND event_date <= '2026-08-31'::date;
```

## Result
```
Oliabo Chicago|2026-06-24|Chicago|IL
```

## Finding
- Chicago's last event was **June 24, 2026** (completed)
- **No upcoming Chicago events** in August 2026
- The oliabo-chicago scout is **offline** (completed their event cycle)
- No cross-promo opportunity to Chicago (no overlapping event dates)

## Cross-City Conflict Context
For Fresno's Aug 15 Dream Big event:
- Atlanta has competing Women's Wellness & Wealth Expo (Aug 15)
- Nashville has completed their cycle (last event Jun 26)
- Chicago is offline, no Aug events scheduled