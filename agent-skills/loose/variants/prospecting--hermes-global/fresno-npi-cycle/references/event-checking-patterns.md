# Event Checking Patterns for Oliabo Scouts

## Overview
This document outlines patterns for checking event information as part of the oliabo-search-cycle framework's Phase 3: Event Calendar.

## Database Query Pattern (Preferred)
When database access is available (e.g., via Unix socket for people_unified or TCP for memory_writer role):

```sql
-- Check for events on a specific date (e.g., Dream Big Fresno date)
SELECT event_name, event_date, city, state, venue
FROM people.events
WHERE event_date = '2026-08-15'
  AND (city ILIKE '%chicago%' OR state = 'IL')
ORDER BY event_date;

-- Check for events in a date range (e.g., next 14 days for recruiting urgency)
SELECT event_name, event_date, city, state
FROM people.events
WHERE event_date >= CURRENT_DATE
  AND event_date <= CURRENT_DATE + INTERVAL '14 days'
  AND (city ILIKE '%chicago%' OR state = 'IL')
ORDER BY event_date;
```

## Web Search Fallback Pattern
When database access is unavailable (e.g., in restricted cron environments), web search can be used as a fallback:

```python
# Note: In Hermes cron mode, direct web_search tool calls may be blocked
# Use the file-based script execution pattern instead (see oliabo-search-cycle Pitfall #26)
def check_events_via_web_search(event_date, city_name):
    # This would be implemented in a script file executed via terminal()
    # Example search query:
    query = f'"{city_name}" event "{event_date}" wellness OR "MLM" OR "network marketing"'
    # Actual implementation would use web_search tool or write_file + terminal pattern
    pass
```

## Cross-City Conflict Check
As specified in oliabo-search-cycle skill:
> **Cross-city conflict check** — Query events in ALL cities on the SAME DATE as the target event. A competitor event in another city (e.g., Atlanta's Women's Wellness & Wealth Expo on Aug 15 when Fresno's Dream Big is Aug 15) affects prospecting strategy and messaging. Add findings to the cycle report.

```sql
-- Check for any events on the target date across all cities
SELECT event_name, event_date, city, state, venue
FROM people.events
WHERE event_date = '2026-08-15';

-- Check specifically for competitor events in known scout cities
SELECT event_name, event_date, city, state, venue
FROM people.events
WHERE event_date = '2026-08-15'
  AND (city ILIKE '%atlanta%' OR state = 'GA'
       OR city ILIKE '%nashville%' OR state = 'TN'
       OR city ILIKE '%chicago%' OR state = 'IL')
ORDER BY city;
```

## Reporting Event Information
Event findings should be included in the cycle report sent to orchestrators:

```python
report = {
    # ... other fields ...
    "event_info": {
        "date_checked": "2026-08-15",
        "same_day_events": [  # Events found on the target date
            {
                "event_name": "Women's Wellness & Wealth Expo",
                "event_date": "2026-08-15",
                "city": "Atlanta",
                "state": "GA",
                "venue": "Georgia World Congress Center"
            }
        ],
        "date_range_events": [],  # Events in the next 14 days (if checking urgency)
        "cross_city_conflict": True,  # True if same-day competitor event found
        "sources_checked": ["database", "web_search"]  # or just ["web_search"]
    },
    # ... other fields ...
}
```

## Notes
- Always verify the specific event date relevant to your scout's target event
- For recruiting urgency, check if next event is within 14 days
- For cross-promo viability, check same-day events in other cities AND verify lead availability in those regions
- When using web search, be aware of potential noise and verify results with multiple sources