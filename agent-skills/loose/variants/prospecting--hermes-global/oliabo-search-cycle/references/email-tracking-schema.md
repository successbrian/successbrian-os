# email_tracking Table Schema & Query Patterns

> Schema reference for `people.email_tracking` — the event-log table that records
> email sends, opens, clicks, bounces, and unsubscribes for the pipeline.

## Table Structure

Discovered via `\d people.email_tracking` (verified Jul 13, 2026 — Cy110):

| Column | Type | Notes |
|--------|------|-------|
| `id` | integer | PK |
| `email_id` | integer | FK → `people.emails.id` (**NOT** a direct email string) |
| `person_id` | integer | FK → `people.people.id` |
| `event_type` | text | e.g. 'send', 'open', 'click', 'bounce', 'unsubscribe' |
| `event_date` | text | Stored as text (not timestamp) — use `created_at` for ordering |
| `source` | text | Where this event originated |
| `ip_address` | text | From the event |
| `user_agent` | text | User-agent string |
| `metadata` | jsonb | Arbitrary event metadata |
| `created_at` | timestamp | Use this for time-based queries instead of `event_date` |

### Foreign Keys

- `email_id` → `people.emails.id` (the actual email string lives in `emails.email`)
- `person_id` → `people.people.id`

## CRITICAL: No `recipient` or `recipient_email` Column

**`people.email_tracking` has NO `recipient` or `recipient_email` column.**

The following query WILL fail:

```sql
-- ❌ ERROR: column e.recipient_email does not exist
SELECT COUNT(DISTINCT e.recipient_email)
FROM people.email_tracking e
JOIN people.pipelines p ON p.person_id = e.person_id
WHERE p.pipeline = 'oliabo_chicago';
```

**Always join through `people.emails`:**

```sql
-- ✅ Correct — joins through emails table
SELECT COUNT(DISTINCT em.email)
FROM people.email_tracking t
JOIN people.emails em ON em.id = t.email_id
JOIN people.pipelines p ON p.person_id = t.person_id
WHERE p.pipeline = 'oliabo_chicago';
```

## Common Query Patterns

### Total Tracking Events for a Pipeline (the "sent" metric)

This is the count reported as "sent" in cycle reports (e.g. 86,775):

```sql
SELECT COUNT(*)
FROM people.email_tracking t
JOIN people.pipelines p ON p.person_id = t.person_id
WHERE p.pipeline = 'oliabo_chicago';
```

**Important:** This counts ALL event types (opens, clicks, bounces, unsubscribes),
not just sends. The name "sent" is a legacy label. It measures total email
engagement volume, not unique recipients contacted.

### Unique Recipients Contacted

To count how many distinct email addresses received at least one email:

```sql
SELECT COUNT(DISTINCT em.email)
FROM people.email_tracking t
JOIN people.emails em ON em.id = t.email_id
JOIN people.pipelines p ON p.person_id = t.person_id
WHERE p.pipeline = 'oliabo_chicago';
```

### Breakdown by Event Type

```sql
SELECT t.event_type, COUNT(*) as cnt
FROM people.email_tracking t
JOIN people.pipelines p ON p.person_id = t.person_id
WHERE p.pipeline = 'oliabo_chicago'
GROUP BY t.event_type
ORDER BY cnt DESC;
```

### Sends Only (Filter by event_type)

```sql
SELECT COUNT(*)
FROM people.email_tracking t
JOIN people.pipelines p ON p.person_id = t.person_id
WHERE p.pipeline = 'oliabo_chicago'
  AND t.event_type = 'send';
```

## Distinguishing Metrics

| Metric | What It Measures | Query Pattern | Typical Chicago Value |
|--------|-----------------|---------------|----------------------|
| **Pipeline total** | People in pipeline | `COUNT(DISTINCT pl.person_id) FROM pipelines pl` | ~400,000 |
| **Sent events** | Total tracking events (all types) | `COUNT(*) FROM email_tracking JOIN pipelines` | ~86,775 |
| **Unique recipients** | Distinct emails contacted | `COUNT(DISTINCT em.email)` via emails join | ~3,367 |
| **Email coverage** | Pipeline people with an email address | `COUNT(DISTINCT e.person_id) FROM emails e JOIN pipelines` | ~2,052 (ecosystem) |
| **Enrichment %** | Pipeline people with lead_score >= 40 | `lead_score >= 40` join | ~7.3% |

## Pitfalls

- **No direct email string in email_tracking** — Always join to `people.emails`.
  The column name is `email_id`, joining to `emails.id`, with the actual address
  in `emails.email`.
- **event_date is TEXT** — Cannot compare with `>`, `<`, or `BETWEEN`. Use
  `created_at` (timestamp) for time-window queries.
- **event_type is unbounded** — Not an enum. Values like 'send', 'open', 'click',
  'bounce', 'unsubscribe' are convention-based. Always filter by event_type when
  computing meaningful metrics.
- **Pipeline join can be expensive** — `pipelines` has 400K+ rows. Use indexed
  columns (`pipelines.pipeline`, `pipelines.person_id`) in WHERE clauses to
  avoid seq scans. If the query times out, use a subquery filtering by
  pipeline first, then join to email_tracking.
