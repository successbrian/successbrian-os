# Sequence-Drift Guard for the Insert Stage (people_unified)

The `people.people` table is written concurrently by many agents (the MSV/swarm
enrichment pipeline, multiple scout agents) all consuming `people.people_id_seq`
via `nextval()`. The insert stage must guard the sequence BEFORE inserting or it
risks `nextval()` returning an already-used id (duplicate-key violation).

## The correct guard

```sql
SELECT setval('people.people_id_seq',
    GREATEST((SELECT COALESCE(MAX(id),0) FROM people.people),
             (SELECT last_value FROM people.people_id_seq)),
    true);
```

Then insert each row with `id = nextval('people.people_id_seq')`.

## Why GREATEST(MAX(id), last_value) — NOT plain setval(MAX(id))

A plain `setval(seq, MAX(id), true)` can **LOWER** the sequence. The concurrent
swarm may have already consumed `nextval()` values beyond `MAX(id)` in an
uncommitted transaction. Setting the sequence to `MAX(id)` drops it below those
in-flight values, so the next `nextval()` collides with a value another process
is about to commit.

`GREATEST(MAX(id), last_value)` never lowers the sequence below its current
position, so it is safe under concurrency.

## Healthy invariant

- **Healthy:** `last_value >= max(id)` — the next `nextval()` returns
  `last_value + 1 > max(id)`, no collision. `last_value == max(id)` is NORMAL
  immediately after an insert (the last-issued id equals the max id).
- **Danger:** `last_value < max(id)` — the sequence has drifted BEHIND the table
  (e.g. after mass deletes or a bad setval). `nextval()` will return an id that
  already exists.

## Verifying after insert

```sql
SELECT last_value FROM people.people_id_seq;   -- should be >=
SELECT MAX(id) FROM people.people;             -- this
```

Do NOT flag `last_value == max(id)` as a bug — it is the expected end state.

## Where this lives

`scripts/insert-netnew.py` (the canonical blog-scout insert script) carries this
guard. Any ad-hoc insert script for `people.people` should use the same
GREATEST-based guard, never a plain `setval(seq, MAX(id), true)`.

First observed Aug 27, 2026 (cron #4): the concurrent swarm advanced the sequence
270211704 → 270211716 between two verify runs, confirming live concurrent
`nextval()` consumption.
