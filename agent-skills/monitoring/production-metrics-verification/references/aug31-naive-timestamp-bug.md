# Aug 31 — production_tracker.py Naive Timestamp Bug (Pattern 8)

## Symptom
Cron run at 2026-08-31 18:00 fired 6 critical alerts. Two were clearly wrong:

- `oliabo_leads.leads_produced_hour = 0.0` (target 45)
- `oliabo_leads.leads_with_email_hour = 0.0` (target 40)

Direct ground-truth queries against the source table:

```sql
SELECT count(*) FROM lead_scraper.oliabo_leads
WHERE created_at > now() - interval '1 hour';
-- Result: 232  (way above the 45/hr target)

SELECT count(*) FROM lead_scraper.oliabo_leads
WHERE created_at > now() - interval '1 hour' AND email IS NOT NULL AND email <> '';
-- Result: 2 in last hour, 8,636 in last 24h (well above 40/hr target)
```

The script's exact query returned 0. An almost-identical query with no spacing changes (`NOW()` → `now()`, `INTERVAL '1 hour'` → `interval '1 hour'`) returned 232. **Same DB. Same column. Different answer.**

## Root cause
`lead_scraper.oliabo_leads.created_at` is `timestamp WITHOUT time zone` (naive), but the script compares it with `NOW() - INTERVAL '1 hour'`, which returns `timestamptz`.

Verified via:
```sql
SELECT column_name, data_type FROM information_schema.columns
WHERE table_schema='public' AND table_name='oliabo_leads' AND column_name='created_at';
-- data_type: 'timestamp without time zone'

SELECT now(), created_at, (now() - created_at) AS age
FROM oliabo_leads ORDER BY created_at DESC LIMIT 1;
-- now() - created_at = ~5h 6m for a row that arrived minutes ago
-- Proof: server TZ is America/Chicago (UTC-05), naive values are stored as local
```

Postgres compares `timestamptz` > `timestamp` by implicitly casting the naive side to UTC. When naive `created_at` represents local time without an offset marker, this cast shifts the boundary by the server's UTC offset. The script's "last 1 hour" predicate effectively asks for rows that are 5-6 hours older than the now() value, not 1 hour — which matches *zero* of the recent rows.

The bug fires for ALL four metrics the script collects from `oliabo_leads` (leads_produced_hour, leads_produced_day, leads_with_email_hour, leads_total — though `leads_total` doesn't filter by time so it survived).

## Verification recipe (when this pattern is suspected)

```sql
-- 1. Column type
SELECT column_name, data_type FROM information_schema.columns
WHERE table_schema=? AND table_name=? AND column_name=? AND data_type LIKE '%time%';

-- 2. Compare server clock vs latest row
SELECT now() server_now, MAX(created_at) latest, (now() - MAX(created_at))::interval AS age
FROM <table>;

-- 3. Three query forms side-by-side
SELECT 'script_form' tag, count(*) FROM <table> WHERE created_at > NOW() - INTERVAL '1 hour'
UNION ALL
SELECT 'lowercase',   count(*) FROM <table> WHERE created_at > now() - interval '1 hour'
UNION ALL
SELECT 'explicit_tz', count(*) FROM <table> WHERE created_at AT TIME ZONE 'UTC' > NOW() - INTERVAL '1 hour';
```

If `script_form` and `lowercase` return 0 but `explicit_tz` returns the real number, this is Pattern 8.

## Fix (in `~/.hermes/profiles/altair/scripts/production_tracker.py`)

In every `collect_oliabo_leads()` query that compares `created_at` with `NOW()`:

```python
# BEFORE
ch.execute("""
    SELECT count(*) FROM oliabo_leads
    WHERE created_at > NOW() - INTERVAL '1 hour'
""")

# AFTER
ch.execute("""
    SELECT count(*) FROM oliabo_leads
    WHERE created_at AT TIME ZONE 'UTC' > NOW() - INTERVAL '1 hour'
""")
```

Apply to: `leads_produced_hour`, `leads_with_email_hour`, `leads_produced_day`.

### Long-term fix (one DDL, no more timezone surprises):
```sql
ALTER TABLE lead_scraper.oliabo_leads
  ALTER COLUMN created_at TYPE timestamptz
  USING created_at AT TIME ZONE 'UTC';
```
Then drop the `AT TIME ZONE 'UTC'` casts from the script — Postgres will compare two timestamptz values unambiguously.

## Lesson captured
When a metric says "0" and the source table says "many", the FIRST thing to check is the comparison, not the worker. Inspect column types before debugging processes. Three query forms side-by-side (script_form / lowercase / explicit-tz cast) localizes the bug in 5 seconds.

This is the dominant production-tracker bug pattern so far — has hit `oliabo_leads` and would hit any other naive-timestamp pipeline table added to the script.