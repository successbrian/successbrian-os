# Schema Existence Check (2026-11-23)

**Rule**: Never assume a schema exists just because it's referenced in second_brain entries. Cross-database schema drift is real.

## Lesson: people_unified.people does NOT exist

- **Old belief** (from 2026-11-06): `people_unified.people` is 211,340,060 rows (160 GB). Schema: people, people_emails, people_occupations, people_addresses.
- **Reality (2026-11-23)**: `people_unified` schema DOES NOT EXIST on this system. The 211M count was stale from a prior system. Actual table: `ecosystem_central.public.people_people` with 36 records.
- **Impact**: 2 second_brain entries (103595, 103599) propagated stale schema info as fact. Both updated in this run.

## Pattern for future runs

Before querying ANY table referenced in second_brain:

```sql
-- Step 0: Check if schema+table exists across all known DBs
SELECT table_catalog, table_schema, table_name
FROM information_schema.tables
WHERE table_name = '<name>'
ORDER BY table_catalog, table_schema;
```

If schema not found, flag the referencing second_brain entry as STALE and mark it for Brian review. Do NOT assume the table is hidden behind a different schema name.

## Known databases to check

- `ecosystem_central` (primary)
- `successbrian_os`
- `leads_db`

## Related cross-db lessons

See `reverification-sql-cron-pattern.md` in same references/ for additional cross-database table discovery patterns.
