# Email Query Pattern — Verified Working (Jul 14, 2026)

## Problem
The `people.emails` table join times out due to 6M+ rows.

## Solution: Use primary_email field
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND p.primary_email IS NOT NULL;
```

Result: **1,668 emails** (2.8% coverage)

## Alternative: JOIN-limited to pipeline
```sql
SELECT COUNT(DISTINCT e.person_id)
FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno';
```

This works but is slower than primary_email method.

## Events Query — Correct Column Name
The `people.events` table uses `city` column (not `event_city`).

```sql
SELECT event_name, city, state, event_date 
FROM people.events 
WHERE event_date = '2026-08-15';
-- Result shows: Women's Wellness & Wealth Expo (Atlanta, GA) + Dream Big Fresno (CA)
```