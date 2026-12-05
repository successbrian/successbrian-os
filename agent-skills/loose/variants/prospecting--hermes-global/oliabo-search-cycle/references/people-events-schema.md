# people.events Table Schema

Discovered via `information_schema.columns` query on `people_unified.people.events`
(confirmed Jul 12, 2026).

## Columns

| # | Column | Type | Notes |
|---|--------|------|-------|
| 1 | `id` | integer | PK |
| 2 | `event_name` | text | e.g. "Oliabo Chicago", "SCW Atlanta MANIA" |
| 3 | `event_type` | text | e.g. "conference", "expo", "networking", "summit" |
| 4 | `city` | text | Event city |
| 5 | `state` | text | Event state (2-letter) |
| 6 | `pipeline` | text | FK-style to `people.pipelines.pipeline` — e.g. `oliabo_chicago` |
| 7 | `event_date` | date | Date-only (no time component) |
| 8 | `start_time` | time | Without timezone — local venue time |
| 9 | `end_time` | time | Without timezone |
| 10 | `venue` | text | **NOT `venue_name`** — column is just `venue` |
| 11 | `address` | text | Street address |
| 12 | `speaker` | text | Speaker/presenter name |
| 13 | `has_speaker` | boolean | Flag |
| 14 | `has_giveaways` | boolean | Flag |
| 15 | `has_evoo` | boolean | Flag — Evoo Oil product presence |
| 16 | `has_flex` | boolean | Flag — FLEX product presence |
| 17 | `special_notes` | text | Free-text notes |
| 18 | `is_active` | boolean | Whether event is still active |
| 19 | `created_at` | timestamp | Without timezone |

## Common Queries

```sql
-- All events for a pipeline
SELECT event_name, event_date, venue, city, state
FROM people.events
WHERE pipeline = 'oliabo_chicago'
ORDER BY event_date DESC;

-- Future events only (use for event-gap detection)
SELECT event_name, event_date, venue, city
FROM people.events
WHERE pipeline = 'oliabo_chicago'
  AND event_date >= CURRENT_DATE
ORDER BY event_date;

-- Event count by pipeline (fleet-level view)
SELECT pipeline, COUNT(*) as cnt
FROM people.events
GROUP BY pipeline
ORDER BY cnt DESC;
```

## Pitfalls

- **Column name `venue`, not `venue_name`** — Writing `venue_name` returns `ERROR: column "venue_name" does not exist`. The only venue column is `venue`.
- **No foreign key constraint** — The `pipeline` column references pipeline names by convention only. No FK ensures the pipeline name exists in `people.pipelines`.
- **`event_date` is date-only** — Cannot store multiple days in one row. Multi-day events (e.g. Veggie Fest Aug 8-9) need either separate rows or a convention (use start date and document duration in `special_notes`).
- **Timezone-naive** — `start_time` and `end_time` are `time without time zone`. Interpret as local venue time. The `created_at` is also naive — assume UTC.
