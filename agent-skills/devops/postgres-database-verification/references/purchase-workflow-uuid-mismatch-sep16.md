# Purchase Workflow UUID vs Integer Mismatch (Sep 16 2026)

## Error
```
operator does not exist: uuid = integer
LINE 4:                 WHERE deal_id = 818801;
                                      ^
HINT: No operator matches the given name and argument types. You might need to add explicit type casts.
```

## Context
The purchase_workflow subsystem (dealsdesk) was inserting integer deal IDs into WHERE clauses against UUID-typed columns. Happened hourly (6 errors in 6 hours at 18:07, 22:07, 23:07 UTC on Sep 16).

## Root Cause
Tables have both `deal_id` (integer) and `deal_uuid` (uuid) columns. Code was passing integer values to WHERE clauses against UUID-typed columns in purchase workflow functions/views.

## Fix
- Use `deal_uuid` (uuid type) when joining to UUID columns
- Or cast explicitly: `WHERE deal_id = '818801'::uuid`
- Verify column types before writing WHERE clauses: `SELECT column_name, data_type FROM information_schema.columns WHERE table_name='X'`

## See Also
- Pitfall in postgres-database-verification skill: "UUID vs integer column type mismatch in WHERE clauses"