# Events Table Schema (Verified Jul 15, 2026)

## Correct Column Names

The `people_unified.people.events` table uses these column names:

| Column | Type |
|--------|------|
| id | integer |
| event_name | text |
| event_type | text |
| city | text (NOT event_city) |
| state | text |
| pipeline | text |
| event_date | date |
| start_time | time |
| end_time | time |
| venue | text |
| address | text |
| speaker | text |
| has_speaker | boolean |
| has_giveaways | boolean |
| has_evoo | boolean |
| has_flex | boolean |
| special_notes | text |
| is_active | boolean |
| created_at | timestamp |

## Working Query

```sql
-- Correct query for Aug 15 events
SELECT event_name, city, state, event_date 
FROM people.events 
WHERE event_date = '2026-08-15';
```

## Common Failures

```sql
-- ❌ WRONG - event_city column does not exist
SELECT event_name, event_city, event_date FROM people.events WHERE event_date = '2026-08-15';
-- ERROR: column "event_city" does not exist

-- ✅ CORRECT
SELECT event_name, city, state, event_date FROM people.events WHERE event_date = '2026-08-15';
```

## Cross-City Event Check Pattern (Jul 15)

When querying for same-day competitors:

```sql
-- Check for any events on Dream Big Fresno date (Aug 15)
SELECT event_name, city, state, event_date 
FROM people.events 
WHERE event_date = '2026-08-15'
ORDER BY event_date;

-- Result shows competitor event in Atlanta, GA
-- Women's Wellness & Wealth Expo & Retreat | Atlanta | GA
-- Dream Big Fresno | Fresno | CA
```