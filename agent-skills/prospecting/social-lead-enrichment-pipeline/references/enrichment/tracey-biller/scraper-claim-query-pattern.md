# MSV Scraper Claim Query Pattern

## The Problem

The `msv_scraper.py` claim function uses `FOR UPDATE SKIP LOCKED` to claim records from `people.people` for processing. The original query used a **correlated subquery** to fetch phone numbers:

```sql
(SELECT phone FROM people.phones ph WHERE ph.person_id = p.id LIMIT 1) as phone
```

On a 1.7M-row `people.people` table with a 2.6M-row `people.phones` table, this subquery executes **once per candidate row**, causing the query to hang for 30+ seconds or timeout entirely.

## The Fix

Replace the correlated subquery with a **CTE (Common Table Expression)** that pre-computes the phone map:

```sql
WITH phone_map AS (
    SELECT DISTINCT ON (person_id) person_id, phone 
    FROM people.phones 
    WHERE phone IS NOT NULL AND phone != ''
),
claimed AS (
    SELECT p.id, p.first_name, p.last_name, p.city, p.state, p.extra_data,
           pm.phone
    FROM people.people p
    LEFT JOIN phone_map pm ON pm.person_id = p.id
    WHERE msv_date IS NULL
      AND primary_email IS NULL
      ...
    LIMIT %s
    FOR UPDATE SKIP LOCKED
)
```

`DISTINCT ON (person_id)` ensures we get exactly one phone per person (the first matching row). The CTE is evaluated once, not per candidate row.

## Why `FOR UPDATE SKIP LOCKED` Works Across Machines

32 scrapers across 2 machines (Alpha + Zero) all use the same claim query with `FOR UPDATE SKIP LOCKED`. This is safe because:

1. **`FOR UPDATE`** — locks the selected rows so no other transaction can claim them
2. **`SKIP LOCKED`** — skips any rows already locked by another scraper, rather than waiting
3. **No duplicate claims** — each row is claimed exactly once by whichever scraper gets there first
4. **Different DB connections** — each scraper has its own connection pool, so locks are per-connection

## Performance

- **Before (correlated subquery):** Query hangs >30s on 1.7M rows
- **After (CTE + DISTINCT ON):** Query completes in <3s
- **Effective claim rate:** ~50-100 records/min across 32 scrapers (limited by Playwright scrape time, not query time)

## Related

- The `SELECT DISTINCT ON` pattern requires an `ORDER BY` to control which row is returned. Without explicit ordering, PostgreSQL picks the first matching row by physical storage order.
- `LEFT JOIN` vs `INNER JOIN` — use LEFT JOIN because many people won't have phone records, and we still want to claim them (the scraper can find a phone via MSV even if they don't have one in our DB).
- The `max_connections` in PostgreSQL should be high enough for 32+ scrapers (each scraper opens ~1-4 connections). Default 100 connections is fine for 32 scrapers.
