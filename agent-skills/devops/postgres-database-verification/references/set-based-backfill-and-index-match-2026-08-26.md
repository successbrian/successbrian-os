# Set-Based Backfill + Exact Index-Expression Match (Aug 26, 2026)

Two techniques proven while backfilling 1.94M NULL `connected_person_id` values in
`people.personal_connections` (against the 205M-row `people.people` table).

## 1. Index expression must match EXACTLY (TRIM matters)

This predicate does a full seq scan (catastrophic on 205M rows):

```sql
WHERE lower(first_name || ' ' || last_name) = lower('Margaret Stiller')
-- Seq Scan on people  (cost=0.00..13520802.60 ...)
```

The existing index is defined with a `TRIM(BOTH FROM ...)` wrapper, so the above expression
does NOT match it:

```sql
-- index: idx_people_full_name_lower
CREATE INDEX idx_people_full_name_lower ON people.people
  USING btree (lower(TRIM(BOTH FROM ((first_name || ' '::text) || last_name))));
```

Byte-matching the predicate to the index expression flips it to an Index Scan:

```sql
WHERE lower(TRIM(BOTH FROM (first_name || ' ' || last_name))) = lower(TRIM(BOTH FROM 'Margaret Stiller'))
-- Index Scan using idx_people_full_name_lower  (cost=0.57..3704.64 ...)
```

**Rule:** run `EXPLAIN` before any name-lookup/backfill on a big table. If you see `Seq Scan`,
copy the `indexdef` expression from `pg_indexes` verbatim into your predicate.

## 2. Set-based backfill beats row-by-row

Scale: 1,942,264 NULL rows, 885,029 distinct names. A Python loop (SELECT candidate + UPDATE
per row) = ~4M round-trips = hours.

One statement does it:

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
SELECT lname, pid FROM counted WHERE cnt = 1;   -- only unambiguous names

CREATE INDEX ON conn_resolve (lname);

UPDATE people.personal_connections pc
SET connected_person_id = r.pid
FROM conn_resolve r
WHERE pc.connected_person_id IS NULL
  AND lower(TRIM(BOTH FROM pc.connected_name)) = r.lname;
```

Result: 125,039 unique names resolved in one pass.

## Safety property (verify before trusting)

Only link when the name maps to EXACTLY ONE person. Common names must stay NULL, never guessed:

| name | matches | action |
|------|---------|--------|
| Maria Garcia | 2,600 | leave NULL (ambiguous) |
| Young Kim | 2,389 | leave NULL |
| Michael Brown | 10,403 | leave NULL |
| Renee Bourque | 1 | link |

Verify with a sample of common names (`count(*) > 1` expected) plus a few `count(*) = 1` names
before running the full UPDATE.

## Notes

- The `.sql` backfill script was created at `/home/successbrian/scripts/backfill_connections.sql`
  (and a now-superseded row-by-row `/home/successbrian/scripts/backfill_connections.py`).
- Run long set operations via `terminal(background=True, notify_on_complete=True)` — the
  CREATE TEMP TABLE took minutes against 205M rows, and a foreground psql would time out.
- `sudo -u postgres psql -f /path/script.sql` cannot read files under `/tmp` owned by another
  OS user ("Permission denied") — put the script somewhere postgres can read, or pipe via stdin.
