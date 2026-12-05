-- calendar schema DDL — altair.public, localhost PostgreSQL
-- Built Jul 30, 2026. K11-ALPHA. Connect: psql -h localhost -U altair -d altair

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
    day_of_week INT NOT NULL CHECK (day_of_week BETWEEN 0 AND 6),  -- 0=Sun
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

-- Seeded data
INSERT INTO calendar.systems (name, description) VALUES
    ('crew2', 'Crew 2 — employer'),
    ('idemia', 'Idemia — security/shift work');

-- Crew 2 blocks
INSERT INTO calendar.blocks (system_id, day_of_week, start_time, end_time, label, location) VALUES
    (1, 1, '07:30', '16:00', 'Crew 2 Office (+bus)', 'office'),
    (1, 2, '07:30', '16:00', 'Crew 2 Office (+bus)', 'office'),
    (1, 4, '07:30', '16:00', 'Crew 2 WFH', 'home'),
    (1, 5, '07:30', '16:00', 'Crew 2 WFH', 'home'),
    (1, 6, '07:00', '15:30', 'Crew 2 WFH', 'home');

-- Idemia blocks
INSERT INTO calendar.blocks (system_id, day_of_week, start_time, end_time, label, location) VALUES
    (2, 3, '17:30', '02:00', 'Idemia Shift', 'idemia'),
    (2, 4, '17:30', '02:00', 'Idemia Shift', 'idemia'),
    (2, 5, '17:30', '02:00', 'Idemia Shift', 'idemia'),
    (2, 0, '02:00', '14:30', 'Idemia Shift (Sun)', 'idemia');

-- Known overrides
INSERT INTO calendar.overrides (system_id, override_date, cancelled, label, reason) VALUES
    (1, '2026-09-07', TRUE, 'Labor Day — Crew 2 off', 'Holiday'),
    (1, '2026-08-15', TRUE, 'Family Reunion — Crew 2 off', 'Family Event');
