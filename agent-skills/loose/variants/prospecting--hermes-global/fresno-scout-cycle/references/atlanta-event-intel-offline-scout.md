# Atlanta Event Intelligence via Offline Scout Data

**Pattern observed:** When the `oliabo-atlanta` scout is offline on the hub, pipeline data remains queryable via `people_unified`. This enables cross-city intelligence gathering.

## Key Findings (Jul 14-14, 2026)

| Scout | Hub Status | Pipeline Count | Emails | Notes |
|-------|------------|----------------|--------|-------|
| oliabo-fresno | active | 59,091 | 1,499 | 2.5% coverage |
| oliabo-atlanta | offline | 383,619 | 36,736 | 9.6% coverage |

## NPI Cities to Query for Atlanta Metro

When the Atlanta scout is offline and you need to verify/expand Atlanta leads:

```sql
-- Atlanta metro NPI cities (verified Jul 14, 2026)
SELECT DISTINCT city FROM people.people 
WHERE state = 'GA' AND source LIKE 'npi_atlanta%'
ORDER BY city;
```

Expected cities: atlanta, marietta, decatur, lawrenceville, alpharetta, duluth

## Atlanta Event Calendar (Jul 14-15, 2026)

| Event | Date | Notes |
|-------|------|-------|
| SCW Atlanta MANIA Fitness Pro Convention | Jul 31 – Aug 2 | ~50,000 expected attendees, fitness/wellness focus |
| Healthcare & Business Networking (Midtown) | Jul 15 | Strive Networking |
| Black Health Connect Q3 Mixer | Jul 16 | |
| The Reset with Dr. Sherry | Jul 17 | Luxury wellness |
| **Women's Wellness & Wealth Expo & Retreat** | **Aug 15** | **Same-day competitor to Dream Big Fresno** |
| Longevity, Wellness & Biohacking Expo | Aug 29 | |
| Black Men Wellness Day Atlanta | Sep 12 | |

## Cross-City Intelligence Queries

```sql
-- Atlanta pipeline when scout is offline
SELECT COUNT(*) FROM people.pipelines 
WHERE pipeline = 'oliabo_atlanta';

-- Atlanta email count when scout is offline  
SELECT COUNT(DISTINCT person_id) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_atlanta' AND p.primary_email IS NOT NULL;

-- Atlanta event awareness (check people_unified, NOT ecosystem_central)
SELECT event_name, city, state, event_date::text, speaker
FROM people.events 
WHERE is_active = true 
  AND (city ILIKE '%atlanta%' OR event_date = '2026-08-15');
```

Note: `ecosystem_central.events` table may not exist or be empty; use `people_unified.people_events` or `people_unified.events` instead.

## Strategic Implications

1. **Atlanta-Fresno Aug 15 conflict**: Both events on same day gives Fresno unique positioning
2. **Joe Morton advantage**: Fresno event has confirmed speaker; Atlanta does not (speaker field empty in DB)
3. **Email enrichment gap**: Atlanta has 9.6% coverage vs Fresno's 2.5% (Atlanta leads more email-rich)
4. **Lead volume**: Atlanta has ~6.5x Fresno leads; target Atlanta wellness professionals for cross-pollination