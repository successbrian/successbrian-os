# Verified Database Schema — Aug 2026

## Purpose
City-scout skills and cycle scripts may reference outdated database schemas,
wrong table names, or stale column references. This reference documents the
verified live schema as of Aug 7, 2026 and the pitfall that triggered a
correction during a live Fresno scout cycle.

## Verified Schema Map

| Data | Database | Schema | Table | Key Columns |
|------|----------|--------|-------|-------------|
| Pipeline counts | `people_unified` | `people` | `pipelines` | `pipeline`, `state`, `person_id`, `lead_score` |
| Lead details | `people_unified` | `people` | `people` | `first_name`, `last_name`, `lead_score`, `primary_email`, `occupation`, `state`, `city` |
| Event registry | `people_unified` | `people` | `events` | `event_name`, `event_date`, `city`, `state`, `pipeline` |
| Raw lead notes | `ecosystem_central` | `lead_scraper` | `oliabo_leads` | `full_name`, `location_city`, `location_state`, `notes` |

## Critical Pitfall: Wrong Events Table Name

**Symptom:** Cycle script queries `people.oliabo_events` and receives:
```
ERROR: relation "people.oliabo_events" does not exist
```

**Cause:** Multiple scout skills and cycle scripts reference a non-existent
table `people.oliabo_events`. The correct table name is `people.events`.

**Wrong:**
```sql
SELECT name, event_date, metro FROM people.oliabo_events WHERE event_date = '2026-08-15';
```

**Correct:**
```sql
SELECT event_name, event_date, city, state, pipeline FROM people.events WHERE event_date = '2026-08-15';
```

## Verified `people.events` Columns (Aug 7, 2026)

```
id, event_name, event_type, city, state, pipeline, event_date,
start_time, end_time, venue, address, speaker, has_speaker,
has_giveaways, has_evoo, has_flex, special_notes, is_active, created_at
```

**No `metro` column.** Geographic filtering uses `city` + `state` or `pipeline`.

## Verification Pattern

Before querying, confirm the table exists:

```sql
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'people' AND table_name = 'events';
```

If this returns `events`, use `people.events`. If a scout skill references
`people.oliabo_events`, treat it as stale.

## Common Confusions

- `people.pipelines` does **not** exist in `ecosystem_central`
- `lead_scraper.oliabo_leads` has no `event_date` column
- `people.events` uses `event_name`, not `name`
- `people.events` has no `metro` column; use `city` + `state` or `pipeline`

## When to Use This Reference

- A skill's event queries return "relation does not exist"
- Building or auditing scout cycle scripts
- Cross-checking schema before writing new database queries
