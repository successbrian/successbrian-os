# Aug 15, 2026 Events - Verified July 19, 2026

## Two Events on Aug 15

### 1. Dream Big Fresno (Primary Target)
- **City:** Fresno, CA
- **Date:** 2026-08-15
- **Time:** 18:00-20:00
- **Speaker:** Joe Morton (COO)
- **Notes:** Product giveaways, EVOO, FLEX — same format as Oliabo Chicago

### 2. Women's Wellness & Wealth Expo & Retreat (Competitor)
- **City:** Atlanta, GA
- **Date:** 2026-08-15
- **Venue:** Courtyard by Marriott Atlanta Northlake
- **Notes:** Wellness/wealth intersection — high Oliabo relevance. Found via Eventbrite search.

## Cross-City Analysis

| Scout | Status | Aug 15 Leads |
|-------|--------|--------------|
| oliabo-fresno | Active | 111,225 |
| oliabo-nashville | OFFLINE | 0 (no Aug 15 event) |
| oliabo-atlanta | Active on hub | 0 (pipeline empty) |
| oliabo-chicago | Active | — (June event completed) |

### Strategic Opportunity
- Atlanta event competition: Only 1 GA record exists in Fresno pipeline (Clovis, Registered Nurse)
- Cross-promotion potential to Atlanta wellness prospects for Fresno event
- Nashville scout remains offline - no action needed for that market

## Query Patterns

```sql
-- Find Aug 15 events
SELECT event_name, city, state FROM people.events WHERE event_date::text LIKE '2026-08-15';

-- Verify Dream Big Fresno exists
SELECT * FROM people.events WHERE event_name ILIKE '%dream%' AND city ILIKE '%fresno%';

-- Check Atlanta competitor
SELECT * FROM people.events WHERE city ILIKE '%atlanta%' AND event_date = '2026-08-15';
```