# Cross-City Event Check Pattern

## Verified Query (July 20, 2026)
```sql
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE city ILIKE '%chicago%' AND state = 'IL'
```

## Results
- **Oliabo Chicago,2026-06-24,Chicago,IL** — Past event only (June 24, 2026)
- **No upcoming Chicago events detected**

## Usage
Use this pattern for checking any past Oliabo city event when scouting a new city. If an event exists for the same date as your target, investigate cross-promo viability.

## Cross-Promo Viability Check
After confirming events exist in both cities, check lead contamination:
```sql
SELECT state, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = '<target_pipeline>' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state
```

**Threshold**: Only cross-promo when contaminated state has ≥10 wellness/fitness/MLM leads with ≥50% email coverage.