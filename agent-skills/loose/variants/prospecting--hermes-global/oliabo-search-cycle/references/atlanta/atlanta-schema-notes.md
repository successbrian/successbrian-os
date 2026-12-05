# `people.pipelines` Schema — Relevant Columns for Scout Queries

## Pipeline Table (`people.pipelines`)

| Column | Type | Notes |
|--------|------|-------|
| `id` | serial PK | Primary key |
| `person_id` | int FK → `people.people(id)` | Foreign key to people table |
| `pipeline` | text | Pipeline name (e.g. `oliabo_atlanta`) |
| `status` | text | e.g. `suspect`, `qualified`, `contacted` |
| `email_id` | int FK → `people.emails(id)` | ⚠️ FK, not bare email text |
| `phone_id` | int FK → `people.phones(id)` | ⚠️ FK, not bare phone text |
| `created_at` | timestamp | When the record was created |

**Critical distinction:** `email_id` and `phone_id` are foreign keys, not literal text fields.
To count populated emails:

```sql
SELECT COUNT(*) FROM people.pipelines p
JOIN people.emails e ON p.email_id = e.id
WHERE p.pipeline = 'oliabo_atlanta' AND e.email IS NOT NULL AND e.email != '';
```

To count populated phones:

```sql
SELECT COUNT(*) FROM people.pipelines p
JOIN people.phones ph ON p.phone_id = ph.id
WHERE p.pipeline = 'oliabo_atlanta' AND ph.phone IS NOT NULL AND ph.phone != '';
```

## Events Table (`people.events`)

| Column | Type | Notes |
|--------|------|-------|
| `id` | serial PK | |
| `event_name` | text | NOT NULL. Human-readable name |
| `event_type` | text | **NOT NULL** — required on INSERT. e.g. `expo`, `convention`, `mixer`, `festival`, `webinar` |
| `event_date` | date | NOT NULL |
| `start_time` | time | Optional |
| `end_time` | time | Optional |
| `city` | text | |
| `state` | text | |
| `venue` | text | Venue/ location name |
| `address` | text | Street address |
| `speaker` | text | Speaker/headliner name |
| `has_speaker` | boolean | Default false |
| `has_giveaways` | boolean | Default false |
| `has_evoo` | boolean | Default **true** — olive oil relevance flag |
| `has_flex` | boolean | Default **true** |
| `special_notes` | text | Free-text notes/description field (NOT `notes`) |
| `is_active` | boolean | Default true. Whether event is still upcoming/active |
| `pipeline` | text | NOT NULL. Pipeline reference (e.g. `oliabo_atlanta`) |
| `created_at` | timestamp | Default now() |

### Common INSERT pattern

```sql
INSERT INTO people.events
  (pipeline, event_name, event_type, event_date, city, state, is_active, special_notes)
VALUES
  ('oliabo_atlanta', 'Event Name Here', 'expo', '2026-08-29', 'Atlanta', 'GA', true,
   'Notes/details about the event. Source: web search YYYY-MM-DD.');
```

**Known pitfall:** `event_type` is NOT NULL — always provide it.
**Known pitfall:** The free-text column is `special_notes`, not `notes` or `description`.
**Known pitfall:** `has_evoo` defaults to true — remember to set it false for events that aren't olive-oil-relevant.

## Pipeline State File (`~/.pipeline_state.json`)

```json
{
  "pipeline_total": 406626,
  "email_count": 38776,
  "phone_count": 36473,
  "delta": 0,
  "consecutive_zero": 6
}
```

**Discovered pitfall:** When `~/.pipeline_state.json` is fresh/reset with `pipeline_total: 0`, the first-run delta incorrectly equals the full pipeline count. Initialize prev state from the current cycle total on first run to suppress the false delta spike.

## Web Discovery: Finding New Events

When the cycle has no pending directives, use web search to discover events not yet in the DB:

### Search patterns (try in order)
1. `[city] wellness event [month] [year] expo conference`
2. `"Oliabo" [city] event [year]`
3. `"biohacking" OR "longevity" [city] [year] expo`
4. `[city] fitness expo convention [year]`
5. `[MLM company name] [city] [year]` (for competitor events to scout)

### Quality criteria
- Must have a verifiable date, city, and venue
- Prioritize events 2-8 weeks out (near-term actionable)
- Biohacking/longevity expos are high-value for olive oil wellness
- Fitness conventions attract health-conscious network marketing candidates

### Insertion check
Before inserting, confirm event isn't already in DB:
```sql
SELECT id, event_name, event_date, pipeline FROM people.events
WHERE event_name ILIKE '%keyword%' OR event_name ILIKE '%alt-keyword%';
```

## Quick Reference: Common Pipeline Queries

```sql
-- Total pipeline count
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';

-- Status breakdown
SELECT status, COUNT(*) FROM people.pipelines
WHERE pipeline = 'oliabo_atlanta' GROUP BY status ORDER BY status;

-- Recent updates (last 24h)
SELECT COUNT(*) FROM people.pipelines
WHERE pipeline = 'oliabo_atlanta' AND updated_at > NOW() - INTERVAL '24 hours';

-- Active events ordered by date
SELECT id, event_name, event_date, city, state, is_active
FROM people.events WHERE pipeline = 'oliabo_atlanta' ORDER BY event_date;
```
