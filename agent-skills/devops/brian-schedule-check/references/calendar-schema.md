# Calendar Schema — K11-ALPHA (altair DB)

Built Jul 30, 2026. Replaces the old `life_calendar.events` table in `postgres` DB.

## Design Principle

**Idemia and Crew 2 are independent systems.** They share a calendar schema but are never conjoined. Each system owns its own blocks and overrides. Queries can show both side-by-side but never merge them into one "Brian's schedule."

## Schema

```sql
CREATE SCHEMA IF NOT EXISTS calendar;

-- Independent job systems
CREATE TABLE calendar.systems (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Default weekly blocks per system
CREATE TABLE calendar.blocks (
    id SERIAL PRIMARY KEY,
    system_id INT NOT NULL REFERENCES calendar.systems(id),
    day_of_week INT NOT NULL CHECK (day_of_week BETWEEN 0 AND 6),  -- 0=Sun
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    label TEXT,
    location TEXT,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Date-specific overrides (holidays, exceptions)
CREATE TABLE calendar.overrides (
    id SERIAL PRIMARY KEY,
    system_id INT NOT NULL REFERENCES calendar.systems(id),
    override_date DATE NOT NULL,
    start_time TIME,           -- NULL = use default
    end_time TIME,             -- NULL = use default
    cancelled BOOLEAN DEFAULT FALSE,
    label TEXT,
    reason TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(system_id, override_date)
);

-- Merged view: defaults + overrides, 90-day horizon
CREATE OR REPLACE VIEW calendar.effective_day AS
SELECT 
    d.date,
    s.name AS system,
    COALESCE(o.start_time, b.start_time) AS start_time,
    COALESCE(o.end_time, b.end_time) AS end_time,
    CASE 
        WHEN o.cancelled THEN 'CANCELLED'
        WHEN o.id IS NOT NULL THEN 'OVERRIDE'
        ELSE 'default'
    END AS status,
    COALESCE(o.label, b.label) AS label,
    o.reason
FROM generate_series(CURRENT_DATE, CURRENT_DATE + INTERVAL '90 days', '1 day') AS d(date)
CROSS JOIN calendar.systems s
LEFT JOIN calendar.blocks b ON b.system_id = s.id 
    AND b.day_of_week = EXTRACT(DOW FROM d.date)::INT
    AND b.active = TRUE
LEFT JOIN calendar.overrides o ON o.system_id = s.id 
    AND o.override_date = d.date
WHERE b.id IS NOT NULL OR o.id IS NOT NULL
ORDER BY d.date, s.name;
```

## Override Patterns — Three Modes

Overrides handle three cases, all proven Jul 30, 2026:

| Mode | What it does | Example |
|------|-------------|---------|
| **Cancel** | `cancelled=TRUE` — removes an existing shift | Labor Day: Crew 2 off |
| **Modify** | Set explicit `start_time`/`end_time` — change an existing shift | Early release, late start |
| **Add** | Override on a day with no default block — creates a shift | Overtime on a normally-off day |

**Critical rule:** Overrides are per-system, per-date. Never assume a holiday affects both systems — each override is a conscious decision. Labor Day may cancel Crew 2 but NOT Idemia. An Idemia overtime shift on a Monday doesn't touch Crew 2.

```sql
-- Cancel: remove an existing shift
INSERT INTO calendar.overrides (system_id, override_date, cancelled, label, reason)
VALUES (1, '2026-09-07', TRUE, 'Labor Day — Crew 2 off', 'Holiday');

-- Add: create a shift where none exists (overtime)
INSERT INTO calendar.overrides (system_id, override_date, start_time, end_time, label, reason)
VALUES (2, '2026-09-07', '17:30', '02:00', 'Idemia Overtime', 'Overtime');

-- Modify: shift an existing block's times
INSERT INTO calendar.overrides (system_id, override_date, start_time, end_time, label, reason)
VALUES (1, '2026-11-25', '08:00', '12:00', 'Crew 2 — early release', 'Holiday');
```

## Seed Data (current as of Jul 30, 2026)

```sql
INSERT INTO calendar.systems (name, description) VALUES
    ('crew2', 'Crew 2 — office-based job'),
    ('idemia', 'Idemia — security/shift work');

-- Crew 2: 5 days on, 2 off (Wed/Sun). Mon/Tue office, Thu/Fri/Sat WFH.
INSERT INTO calendar.blocks (system_id, day_of_week, start_time, end_time, label, location) VALUES
    (1, 1, '07:30', '16:00', 'Crew 2 Office (+bus)', 'office'),
    (1, 2, '07:30', '16:00', 'Crew 2 Office (+bus)', 'office'),
    (1, 4, '07:30', '16:00', 'Crew 2 WFH', 'home'),
    (1, 5, '07:30', '16:00', 'Crew 2 WFH', 'home'),
    (1, 6, '07:00', '15:30', 'Crew 2 WFH', 'home');

-- Idemia: Wed/Thu/Fri/Sun (unchanged)
INSERT INTO calendar.blocks (system_id, day_of_week, start_time, end_time, label, location) VALUES
    (2, 3, '17:30', '02:00', 'Idemia Shift', 'idemia'),
    (2, 4, '17:30', '02:00', 'Idemia Shift', 'idemia'),
    (2, 5, '17:30', '02:00', 'Idemia Shift', 'idemia'),
    (2, 0, '02:00', '14:30', 'Idemia Shift (Sun)', 'idemia');
```

## Example Override (Labor Day 2026)

Crew 2 is cancelled on Labor Day (Sept 7, 2026). Idemia has no Monday shift, so no override needed — unless Brian picks up overtime, which would be a separate ADD override.

```sql
INSERT INTO calendar.overrides (system_id, override_date, cancelled, label, reason) VALUES
    (1, '2026-09-07', TRUE, 'Labor Day — Crew 2 off', 'Holiday');
```

## Example Override (Family Reunion — Aug 15, 2026)

Crew 2 Saturday shift cancelled for family event. No effect on Idemia (Idemia doesn't run Saturdays).

```sql
INSERT INTO calendar.overrides (system_id, override_date, cancelled, label, reason) VALUES
    (1, '2026-08-15', TRUE, 'Family Reunion — Crew 2 off', 'Family Event');
```

## Common Queries

```sql
-- What's happening right now?
SELECT system, start_time, end_time, status, label
FROM calendar.effective_day
WHERE date = CURRENT_DATE
  AND CURRENT_TIME BETWEEN start_time AND end_time;

-- Today's full schedule
SELECT system, start_time, end_time, status, label
FROM calendar.effective_day
WHERE date = CURRENT_DATE
ORDER BY start_time;

-- Is Brian on Crew 2 right now?
SELECT 1 FROM calendar.effective_day
WHERE date = CURRENT_DATE AND system = 'crew2'
  AND CURRENT_TIME BETWEEN start_time AND end_time AND status != 'CANCELLED';

-- This week at a glance
SELECT date, system, start_time, end_time, status
FROM calendar.effective_day
WHERE date BETWEEN CURRENT_DATE AND CURRENT_DATE + 6
ORDER BY date, system;

-- Upcoming holidays/overrides for next 30 days
SELECT override_date, s.name AS system, cancelled, label, reason
FROM calendar.overrides o
JOIN calendar.systems s ON s.id = o.system_id
WHERE override_date BETWEEN CURRENT_DATE AND CURRENT_DATE + 30
ORDER BY override_date;
```

## Migration Note

This replaces the old `life_calendar.events` table that was in the `postgres` database. If the old `check_brian_schedule.sh` script breaks, use raw SQL against `calendar.effective_day` on `altair` DB (localhost).
