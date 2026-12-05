# Cross-City Event Conflict Response Patterns

## When Target and Competitor Events Share the Same Date

On August 15, 2026, both events occur:
- Dream Big Fresno (target) - Joe Morton (COO) confirmed speaker
- Women's Wellness & Wealth Expo (Atlanta) - No listed speaker

## Strategic Response Options

### 1. Speaker Advantage Messaging
Promote confirmed high-value speakers (Joe Morton COO) vs competitor with no speaker announcements.

### 2. Cross-Promotion Opportunities
When a competing city's scout is OFFLINE (like Atlanta):
- Route GA prospects to target city (Fresno)
- Offer travel incentives
- Emphasize speaker/content advantage

### 3. Query Pattern for Competitor Events
```sql
SELECT event_name, city, state, event_date, speaker 
FROM people.events 
WHERE event_date = '2026-08-15';
```

### 4. Cross-Promo Prospect Identification
```sql
-- Find prospects in competitor city (GA) within target pipeline
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' 
AND UPPER(p.state) = 'GA';
```

## Documented Cases
- Atlanta scout (Jul 20, 2026): OFFLINE, 0 pipeline leads - cross-promotion opportunity captured
- GA prospect in Fresno pipeline: 1 record (Kasey Swafford-Forrest, Registered Nurse)