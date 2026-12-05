# Cross-City Event Check Patterns for Fresno Scout

## Standard SQL Queries

When checking for overlapping events during prospecting cycles, use these patterns:

### Query All Events on Target Date
```sql
SELECT event_name, city, state FROM people.events WHERE event_date = '{TARGET_DATE}'
```
Purpose: Detect same-day competitor events. Returns all events on that date across all cities.

### Query Nashville-Specific Events (for scout rename context)
```sql
SELECT event_name, event_date, city, state, speaker 
FROM people.events 
WHERE (state = 'TN' OR city ILIKE '%nashville%') AND is_active = true
```
Purpose: Verify if Nashville has any upcoming events overlapping with Fresno's target date.

### Query Atlanta-Specific Events (competitor check)
```sql
SELECT event_name, event_date, city, state, speaker 
FROM people.events 
WHERE state = 'GA' AND is_active = true
```
Purpose: Identify competitor events in Atlanta market.

### Query Chicago-Specific Events
```sql
SELECT event_name, event_date, city, state, speaker 
FROM people.events 
WHERE city ILIKE '%chicago%' AND state = 'IL' AND is_active = true
```
Purpose: Cross-city intel for pipeline coordination.

## Execution Pattern (Jul 20, 2026 Verified)

```python
# Event mentions from date query
ev = query_db(f"SELECT event_name, city, state FROM people.events WHERE event_date = '{EVENT_DATE}'")
report["aug15_events"] = []
if ev:
    for line in ev.split("\n"):
        parts = line.split(",")
        if len(parts) >= 3:
            report["aug15_events"].append({"name": parts[0], "city": parts[1], "state": parts[2]})
report["event_mentions"] = len(report["aug15_events"])

# City-specific checks
report["nashville_events_check"] = query_db("SELECT event_name, event_date, city, state FROM people.events WHERE (state = 'TN' OR city ILIKE '%nashville%') AND is_active = true") or "none found"
report["atlanta_events_check"] = query_db(f"SELECT event_name, event_date, city, state FROM people.events WHERE state = 'GA' AND is_active = true") or "none found"
```

## Key Finding (July 20, 2026)

- **Nashville**: Only returned past event `Oliabo Brentwood TN` (June 26, 2026). **No Dream Big Nashville exists.**
- **Atlanta**: Women's Wellness & Wealth Expo (Aug 15) confirmed as same-day competitor to Dream Big Fresno.
- **Chicago**: Only past event found.

This confirms the scout rename context ("formerly Nashville") is historical and does not indicate concurrent event coverage.