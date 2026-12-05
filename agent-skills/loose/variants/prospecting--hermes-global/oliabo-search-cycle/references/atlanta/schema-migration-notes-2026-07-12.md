# Schema Migration Notes — Jul 12, 2026

## Discovery Context

Discovered during Search Cycle 125 (2026-07-12 20:34 UTC) when the Atlanta
cycle script's SQL queries started erroring after a hub restart.

The hub uptime dropped from ~71.4 hours to ~36 minutes — confirming a restart.
After re-registration and heartbeat, pipeline queries revealed two schema
migrations that had silently broken the cycle script.

## Migration 1: Events Table

**Old location:** `lead_scraper.oliabo_events` (ecosystem_central database)

**New location:** `people.events` (people_unified database, schema `people`)

### Schema change

| Field | Old (oliabo_events) | New (events) |
|-------|-------------------|--------------|
| city filter | `city ILIKE 'atlanta'` | `pipeline = 'oliabo_atlanta'` |
| active flag | `active = true` | `is_active = true` |
| database | ecosystem_central | people_unified |

### Correct query

```sql
SELECT COUNT(*) FROM people.events
WHERE pipeline = 'oliabo_atlanta' AND is_active = true
ORDER BY event_date;
```

## Migration 2: Email Tracking Table

**Old location:** `people.email_events` (people_unified database)

**New location:** `people.email_tracking` (people_unified database, same schema)

### Schema

```sql
\d people.email_tracking
id          | integer | not null
email_id    | integer | not null
person_id   | integer | not null
event_type  | text    | not null
event_date  | text    |
source      | text    |
ip_address  | text    |
user_agent  | text    |
metadata    | jsonb   |
created_at  | timestamp | not null default now()
```

### Correct query (use fully-qualified column names)

```sql
SELECT e.event_type, COUNT(*) as cnt, COUNT(DISTINCT e.person_id) as unique_persons
FROM people.email_tracking e
JOIN people.pipelines pl ON pl.person_id = e.person_id
WHERE pl.pipeline = 'oliabo_atlanta'
GROUP BY e.event_type ORDER BY cnt DESC;
```

**Pitfall:** Without table qualifiers (`e.person_id`, `e.event_type`), PostgreSQL
returns `ERROR: column reference "person_id" is ambiguous` because both
`email_tracking` and `pipelines` have a `person_id` column.

## How These Were Found

1. Cycle script ran successfully for A2A hub operations (register, heartbeat, poll, ack)
2. Pipeline SQL queries returned errors for `events_in_db` and `email_events_stats`
3. Checked `\dt lead_scraper.*` — `oliabo_events` table was gone
4. Searched `information_schema.tables WHERE table_name ILIKE '%event%'` across both databases
5. Found `people.events` in people_unified — same query logic, different column names

## Status

- **Cycle 125** (this cycle): Fixed queries, all passed ✅
- **Base cycle script** at `~/.hermes/profiles/oliabo-atlanta/scripts/a2a-atlanta-cycle.py`: Updated with correct table names
- **Default profile's reference script** (`~/.hermes/skills/prospecting/oliabo-search-cycle/references/atlanta/a2a-atlanta-cycle-full.py`): NOT updated (cross-profile)

## Verification

After fixes, all 7 pipeline queries returned clean results:
- pipeline_count: 420,025
- scraper_count: 11,340
- score_distribution: 5 tiers ✅
- email_count: 41,238
- enrichment_distribution: 6 statuses ✅
- email_events_stats: sent=114,839, opened=4
- events_in_db: 20
