# Pattern 14: people_total Full-Table Scan Timeout Causes leads_total Wild Swing

**Date:** 2026-09-01  
**Verified by:** Altair cron run + direct DB queries  
**Severity:** High — makes `leads_total` unusable as a KPI

## Symptom

`production_hourly.leads_total` oscillates between ~17,755 and ~363,213 hour-over-hour without any real ingestion event. The low readings reflect only `lead_scraper.oliabo_leads`; the high readings add `people_unified.people` city-profile feeds. The swing is not gradual — it is a binary on/off depending on whether the second query completed before timeout.

| Hour Bucket | leads_total | What it included |
|---|---|---|
| 2026-09-01 05:00 | 363,213 | legacy + people feeds (query completed) |
| 2026-09-01 06:00 | 17,755 | legacy only (people query timed out) |
| 2026-09-01 07:00 | 17,755 | legacy only (people query timed out) |

## Root Cause

`production_tracker.py` runs this query to sum active city-profile feeds:

```sql
SELECT count(*) FROM people.people WHERE source LIKE '%search%';
```

On the 209M-row `people_unified.people` table:
- Leading wildcard on `source` prevents B-tree index usage
- No `pg_trgm` GIN index exists on `source`
- Query intermittently exceeds default `statement_timeout`
- When it times out, the connection is killed and the script receives 0
- `leads_total = lead_scraper count (17,755) + people count (0)` = 17,755

When the query completes before timeout (e.g., during low-DB-load windows):
- `leads_total = 17,755 + ~345,458` = 363,213

## Verification Queries

```sql
-- Confirm schema
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema='people' AND table_name='people' AND column_name='source';

-- Confirm NO trigram index exists
SELECT indexname, indexdef
FROM pg_indexes
WHERE schemaname='people' AND tablename='people';

-- Time the query directly
\timing on
SELECT count(*) FROM people.people WHERE source LIKE '%search%';
-- Expected: >5s on 209M rows, intermittent timeout

-- Check production_hourly oscillation
SELECT hour_bucket, metric_value
FROM production_hourly
WHERE pipeline_name='oliabo_leads' AND metric_name='leads_total'
  AND hour_bucket >= NOW() - INTERVAL '8 hours'
ORDER BY hour_bucket DESC;
```

## Fix Options

### Option 1: statement_timeout guard (fastest)

In `production_tracker.py`, before the people count query:

```python
pch.execute("SET LOCAL statement_timeout = '3s'")
```

Returns 0 on timeout instead of killing the collection cycle.

### Option 2: pg_trgm index (proper fix)

```sql
CREATE INDEX CONCURRENTLY idx_people_source_trgm
  ON people.people USING gin (source gin_trgm_ops);
```

Allows `LIKE '%search%'` to use the index.

### Option 3: Explicit source list (most deterministic)

If city profiles write with known prefixes (`atlanta_search`, `chicago_search`, etc.):

```sql
SELECT count(*) FROM people.people
WHERE source IN ('atlanta_search', 'chicago_search', 'edina_search', ...)
```

No wildcard needed; B-tree index works.

## Rule

When `leads_total` jumps by >100K between consecutive hours without any ingestion event, assume the metric query is wrong, not the data. The 50K Dallas pipeline goal tracker is unreliable until this is fixed.
