# Independent Systems Calendar — Schema

Two job systems (Crew 2, Idemia) as independent entities. Never conflated. Each owns its own blocks. Overrides are per-system, per-date.

## Schema (altair.public on localhost)

```sql
CREATE SCHEMA IF NOT EXISTS calendar;

CREATE TABLE calendar.systems (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE calendar.blocks (
    id SERIAL PRIMARY KEY,
    system_id INT NOT NULL REFERENCES calendar.systems(id),
    day_of_week INT NOT NULL CHECK (day_of_week BETWEEN 0 AND 6),
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    label TEXT,
    location TEXT,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE calendar.overrides (
    id SERIAL PRIMARY KEY,
    system_id INT NOT NULL REFERENCES calendar.systems(id),
    override_date DATE NOT NULL,
    start_time TIME,
    end_time TIME,
    cancelled BOOLEAN DEFAULT FALSE,
    label TEXT,
    reason TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(system_id, override_date)
);

CREATE VIEW calendar.effective_day AS
SELECT 
    d.date, s.name AS system,
    COALESCE(o.start_time, b.start_time) AS start_time,
    COALESCE(o.end_time, b.end_time) AS end_time,
    CASE WHEN o.cancelled THEN 'CANCELLED'
         WHEN o.id IS NOT NULL THEN 'OVERRIDE'
         ELSE 'default' END AS status,
    COALESCE(o.label, b.label) AS label, o.reason
FROM generate_series(CURRENT_DATE, CURRENT_DATE + INTERVAL '90 days', '1 day') AS d(date)
CROSS JOIN calendar.systems s
LEFT JOIN calendar.blocks b ON b.system_id = s.id 
    AND b.day_of_week = EXTRACT(DOW FROM d.date)::INT AND b.active = TRUE
LEFT JOIN calendar.overrides o ON o.system_id = s.id AND o.override_date = d.date
WHERE b.id IS NOT NULL OR o.id IS NOT NULL
ORDER BY d.date, s.name;
```

## Seeded Data

- Crew 2: Mon/Tue office 7:30-4, Wed OFF, Thu/Fri WFH 7:30-4, Sat WFH 7-3:30, Sun OFF
- Idemia: Wed/Thu/Fri 5:30p-2a, Sun 2a-2:30p
- Overrides: Labor Day Sep 7 (Crew 2 cancelled), Family Reunion Aug 15 (Crew 2 cancelled)
