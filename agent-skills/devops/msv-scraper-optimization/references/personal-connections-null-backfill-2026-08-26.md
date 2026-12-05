# Set-Based NULL Backfill on a 205M-Row Table (Aug 26, 2026)

## Problem

`people.personal_connections` had 1.94M rows with `connected_person_id IS NULL` (relatives
stored as name-only strings, never linked to a person). Needed to backfill the PID by matching
`connected_name` → `people.people` full name — safely, without linking the wrong person.

## Why row-by-row is wrong

1.94M rows × ~2 round-trips (candidate SELECT + UPDATE) = ~4M DB round-trips → hours. A naive
Python loop with a per-row candidate query also risks a **seq scan per row** on the 205M-row
`people.people` table if the predicate doesn't match an index — catastrophic.

## The two things that made it fast AND correct

### 1. Match the exact index expression

The query predicate must byte-for-byte match an existing index expression or Postgres falls
back to a full seq scan. The index `idx_people_full_name_lower` is on:

```sql
lower(TRIM(BOTH FROM (first_name || ' ' || last_name)))
```

So write the predicate EXACTLY that way — `lower(first_name || ' ' || last_name)` (no TRIM)
does NOT use it, and `lower(first_name) || ' ' || lower(last_name)` doesn't either.

Verify with EXPLAIN before running anything against the big table:
```sql
EXPLAIN SELECT id FROM people.people
WHERE lower(TRIM(BOTH FROM (first_name || ' ' || last_name))) = lower(TRIM(BOTH FROM 'Margaret Stiller'));
-- want: Index Scan using idx_people_full_name_lower  (NOT Seq Scan)
```

### 2. Only link when the name resolves to EXACTLY ONE person

Common names are ambiguous. "Maria Garcia" matched 2,600 people; "Michael Brown" matched
10,403. Linking those by name alone corrupts the graph. The safe rule: **link only when
`count(*) OVER (PARTITION BY lname) = 1`.**

## The one-pass SQL (temp table + UPDATE)

```sql
CREATE TEMP TABLE conn_resolve AS
WITH needed AS (
    SELECT DISTINCT lower(TRIM(BOTH FROM connected_name)) AS lname
    FROM people.personal_connections
    WHERE connected_person_id IS NULL
),
matches AS (
    SELECT n.lname, p.id AS pid
    FROM needed n
    JOIN people.people p
      ON lower(TRIM(BOTH FROM (p.first_name || ' ' || p.last_name))) = n.lname
),
counted AS (
    SELECT lname, pid, count(*) OVER (PARTITION BY lname) AS cnt
    FROM matches
)
SELECT lname, pid FROM counted WHERE cnt = 1;

CREATE INDEX ON conn_resolve (lname);

UPDATE people.personal_connections pc
SET connected_person_id = r.pid
FROM conn_resolve r
WHERE pc.connected_person_id IS NULL
  AND lower(TRIM(BOTH FROM pc.connected_name)) = r.lname;
```

## Result (Aug 26, 2026)

- 125,039 distinct names resolved to exactly one person → 139,785 connections linked.
- 1,804,479 remained NULL — deliberately (ambiguous common names, or name not in people.people).
  This is a **data-quality ceiling, not a bug**; resolving them needs a second signal
  (city/state co-location, shared phone/address, birth year), which is a bigger project.

## Lessons

- **Run long set operations in the background** (`terminal background=true` +
  `notify_on_complete=true`) — the `CREATE TEMP TABLE` phase against 205M rows took minutes.
- **Check for still-running background jobs** in `pg_stat_activity` before assuming a query
  "timed out" — a client-side timeout does NOT kill the server-side query; it may complete and
  commit later. Verify by re-querying the target table for the expected effect.
- **Don't re-run the same heavy SQL to "syntax check" it** — piping it through `BEGIN/ROLLBACK`
  executes the full join a second time and contends with the live job. The live job's own
  output is the syntax proof.
- The canonical safe-join property: "link iff name maps to exactly one person" generalizes to
  ANY name→entity resolution backfill on messy data.
