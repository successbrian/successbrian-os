# Cross-City Event Conflict Resolution (Jul 19, 2026)

## Problem Statement
Dream Big Fresno (Aug 15, 2026) has a same-day competitor event in Atlanta: "Women's Wellness & Wealth Expo & Retreat". The Atlanta scout is OFFLINE on the hub with 0 pipeline, creating a cross-promotion opportunity for GA wellness prospects.

## Detection Query (Working)

```sql
-- Query ALL events on the target date to catch cross-city conflicts
SELECT event_name, city, state 
FROM people.events 
WHERE event_date = '2026-08-15'

-- Query competitor city's events for cross-promo intel
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE city ILIKE '%atlanta%' AND state = 'GA'
```

## Conflict Response Patterns

1. **Differentiate the audience** - Atlanta event targets GA wellness prospects; Fresno targets CA metro
2. **Leverage Atlanta's offline status** - No pipeline conflict, but GA wellness prospects in the Fresno pipeline (1 record) could be cross-promoted
3. **Messaging strategy** - Emphasize Joe Morton (COO) speaking at Fresno vs. Atlanta's unnamed speakers

## Metrics from Cycle

| Event | City | State | Notes |
|-------|------|-------|-------|
| Dream Big Fresno | Fresno | CA | Target event, Joe Morton (COO) speaking |
| Women's Wellness & Wealth Expo & Retreat | Atlanta | GA | Competitor, Aug 15 |

## Cross-Promotion Opportunity

- Atlanta scout offline with 0 pipeline
- Fresno pipeline contains 1 GA record (Clovis, Registered Nurse)
- Recommend: Retarget GA wellness prospects in Fresno pipeline to Atlanta messaging

The cycle script should always check for same-date events in other cities to inform targeting strategy.