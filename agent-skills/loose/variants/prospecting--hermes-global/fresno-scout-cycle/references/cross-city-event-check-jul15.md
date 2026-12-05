# Cross-City Event Check Pattern (Verified Jul 15, 2026)

## Query for August 15 Events
```sql
SELECT event_name, city, state, event_date 
FROM people.events 
WHERE event_date = '2026-08-15';
```

## Results (Jul 15, 2026)
| Event | City | State |
|-------|------|-------|
| Women's Wellness & Wealth Expo & Retreat | Atlanta | GA |
| Dream Big Fresno | Fresno | CA |

## Nashville Event Check
```sql
SELECT event_name, city, state, event_date, venue 
FROM people.events 
WHERE city ILIKE '%nashville%' 
ORDER BY event_date DESC LIMIT 5;
```

**Finding**: No Nashville event on Aug 15 exists. Only July 9, 2026 events:
- HoneyFire BBQ Enrichment
- BBQ Directory Sources Logged  
- Taco Directory Sources Logged

These are enrichment entries, NOT Oliabo MLM events.

## Scout Rename Context
- **oliabo-fresno** was formerly **oliabo-nashville**
- The Nashville pipeline (oliabo_nashville) has 367,737 leads but the agent is OFFLINE on hub
- Cross-city contamination check: chicago_search records in Fresno pipeline were cleaned to 0 on Jul 14