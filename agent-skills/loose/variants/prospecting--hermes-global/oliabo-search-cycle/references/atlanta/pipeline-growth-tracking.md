# Pipeline Growth Tracking

Track how the `oliabo_atlanta` pipeline grows over time — detect bulk imports, stagnation, or sudden jumps.

## Daily Pipeline Additions

```sql
SELECT DATE(created_at), COUNT(*)
FROM people.pipelines
WHERE pipeline = 'oliabo_atlanta'
  AND created_at >= NOW() - INTERVAL '7 days'
GROUP BY 1
ORDER BY 1;
```

Example output:
```
2026-07-04|7,793
2026-07-05|10,043
2026-07-07|18,025
2026-07-09|356,539   ← bulk import
2026-07-10|15,476
2026-07-11|77        ← current day partial
```

## Recent Pipeline Additions (24h)

```sql
SELECT COUNT(*)
FROM people.pipelines
WHERE pipeline = 'oliabo_atlanta'
  AND created_at >= NOW() - INTERVAL '24 hours';
```

## New Events Detected

```sql
SELECT id, event_name, event_date, city, created_at
FROM people.events
WHERE pipeline = 'oliabo_atlanta'
  AND created_at >= NOW() - INTERVAL '48 hours'
ORDER BY created_at DESC;
```

Use this to detect newly added events between search cycles.

## Schema Notes: `people.pipelines` Table

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| person_id | integer | FK to people |
| pipeline | text | e.g. 'oliabo_atlanta' |
| status | text | 'suspect', 'prospect', 'contacted' |
| date_entered | date | |
| date_exited | date | |
| entry_method | text | Describes how the record was added (NOT 'source') |
| exited_reason | text | |
| lead_score | smallint | 0-100 score |
| notes | text | |
| created_at | timestamp | Default now() |
| updated_at | timestamp | |
| city | text | |
| state | text | |
| country | text | Default 'US' |
| email_id | integer | |
| phone_id | integer | |
| preferred_contact | text | |

**Important:** There is NO `source` column — use `entry_method` instead. Querying `source` will return "column does not exist".

## Observed Pipeline Milestones

| Date | Total | Notes |
|------|-------|-------|
| Jul 4 | ~7.8K | Early state |
| Jul 5 | ~17.8K | Steady growth |
| Jul 7 | ~35.9K | Continued additions |
| Jul 9 | ~392K | **Massive day: +356K** — likely NPI crawl or AJC archive bulk import |
| Jul 10 | ~408K | Continued additions |
| Jul 11 | ~408K | Current |

The Jul 9 bulk import (+356K in one day) was the largest single pipeline expansion observed.
