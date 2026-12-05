# Large-Table Dedup Strategy

## The Problem

`people.people` contains ~202M rows. A simple existence check like:

```sql
SELECT id FROM people.people
WHERE LOWER(CONCAT_WS(' ', first_name, last_name)) = LOWER(%s)
LIMIT 1;
```

triggers a **sequential scan** of all 202M rows because there's no functional index on `LOWER(CONCAT_WS(...))`. This takes minutes and times out.

## The Solution

### DON'T: SELECT first, then INSERT

Two round-trips. The SELECT blocks for minutes. The INSERT might fail anyway if another thread inserted in between (race condition).

### DO: INSERT with ON CONFLICT DO NOTHING

```sql
INSERT INTO people.people (first_name, last_name, source, ...)
VALUES (%s, %s, %s, ...)
ON CONFLICT DO NOTHING
RETURNING id;
```

PostgreSQL handles the dedup atomically:
- If the row doesn't exist → inserted, RETURNING id returns the new id
- If the row conflicts (unique constraint violation) → silently skipped, RETURNING id returns no rows

This is **one query**, no sequential scan, no race condition.

## When ON CONFLICT Doesn't Work

ON CONFLICT requires a unique constraint or exclusion constraint to detect conflicts. If the table has no unique constraint on (first_name, last_name), every INSERT succeeds and you get duplicates.

For `people.people`, there may not be a formal unique constraint. In that case, consider:
1. Adding a unique constraint: `ALTER TABLE people.people ADD CONSTRAINT uq_people_full_name UNIQUE (first_name, last_name);`
2. Or accept some duplicates and dedup later via a batch job

## Testing

```sql
-- Check for duplicates
SELECT first_name, last_name, count(*)
FROM people.people
GROUP BY first_name, last_name
HAVING count(*) > 1
ORDER BY count(*) DESC
LIMIT 10;
```

## Related

See the `people-discovery-swarm` skill for the full implementation context.
