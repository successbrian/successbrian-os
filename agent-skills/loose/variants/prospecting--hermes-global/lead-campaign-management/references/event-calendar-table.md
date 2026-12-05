# Event Calendar — `people.events` Table

## Purpose

Single source of truth for all official Oliabo events. Any email template can dynamically query this table instead of hardcoding dates. Keeps mentions accurate across all cities.

## Table Structure

```sql
CREATE TABLE people.events (
    id              SERIAL PRIMARY KEY,
    event_name      TEXT NOT NULL,        -- 'Oliabo Edina', 'Dr. Jerry Zoom'
    event_type      TEXT NOT NULL,        -- 'in_person', 'zoom'
    city            TEXT,
    state           TEXT,
    pipeline        TEXT NOT NULL,        -- 'oliabo_edina', 'oliabo_zoom'
    event_date      DATE NOT NULL,
    start_time      TIME,
    end_time        TIME,
    venue           TEXT,
    address         TEXT,
    speaker         TEXT,                 -- 'Joe Morton', 'Dr. Jerry', NULL
    has_speaker     BOOLEAN DEFAULT FALSE,
    has_giveaways   BOOLEAN DEFAULT FALSE,
    has_evoo        BOOLEAN DEFAULT TRUE,
    has_flex        BOOLEAN DEFAULT TRUE,
    special_notes   TEXT,                 -- 'MEET & GREET at 6pm'
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP DEFAULT NOW()
);
```

## Query Pattern for Email Templates

```sql
-- Get next 5 upcoming events for a dynamic email footer
SELECT event_date, event_name, city, speaker, special_notes
FROM people.events
WHERE is_active = TRUE AND event_date >= CURRENT_DATE
ORDER BY event_date
LIMIT 5;

-- Get events specific to one pipeline
SELECT * FROM people.events
WHERE pipeline = 'oliabo_edina' AND event_date >= CURRENT_DATE
ORDER BY event_date;
```

## Joe Morton Tour (June 2026)

Three events in four days with giveaways:

| Date | City | Event |
|------|------|-------|
| Jun 24 (Wed) | Chicago | In-person, giveaways |
| Jun 26 (Fri) | Brentwood TN | In-person, giveaways |
| Jun 27 (Sat, 10am) | Roswell GA | In-person, giveaways |
| Jul 9 (Thu) | Edina SPECIAL | Meet & greet 6pm, then event 6:30pm |

## Populated Events (as of June 12, 2026)

9 events loaded covering June 16 through July 23. Includes:
- June 24 Chicago (Joe Morton, giveaways)
- June 25 Edina (regular)
- June 26 Brentwood TN (Joe Morton, giveaways)
- June 27 Roswell GA 10am (Joe Morton, giveaways)
- July 9 Edina SPECIAL (Joe Morton, meet & greet 6pm)
- July 23 Edina (regular)
- Dr. Jerry Zoom (weekly Tuesday, 3 dates seeded)
