# Knowledge Bridge Constraint & Silent psql Failure Pattern

## The Problem
`altair.knowledge_bridge` has a CHECK constraint on urgency:
```sql
CHECK ((urgency = ANY (ARRAY['routine'::text, 'important'::text, 'critical'::text])))
```

Using any other value (`high`, `medium`, `low`, `normal`) causes a **silent INSERT failure**.

## Why Silent?
The `pg_query()` helper in multiple modules (lyra_router.py, lyra_sbos.py) uses:
```python
r = subprocess.run(["psql", ...], capture_output=True, text=True)
return r.stdout.strip()  # Returns empty string on error — no error check!
```

psql returns exit code 1 on constraint violation, but stdout is empty. The caller never sees the error.

## Fix Applied (Jul 31, 2026)
1. Added `raise RuntimeError` in `lyra_router.pg_query()` when returncode != 0
2. Mapped all routing table priorities to valid values:
   - `critical` → `critical` (unchanged)
   - `high` → `important`
   - `medium`/`normal` → `routine`
3. Added `error` field to route_batch results so failures are logged

## ⚠️ SQL NULL vs String 'NULL' (Related Pitfall)
Passing `'NULL'` as a SQL string to a jsonb parameter fails:
```python
# WRONG — 'NULL' is not valid JSON
details_json = "NULL"
sql = f"'{details_json}'"  # → 'NULL' (string, not SQL NULL)

# RIGHT
details_sql = "NULL"  # unquoted SQL NULL
# Or with jsonb cast:
details_sql = f"'{json_str}'::jsonb"
```

## Verification
```sql
-- Check valid urgency values
SELECT conname, pg_get_constraintdef(oid) 
FROM pg_constraint 
WHERE conrelid='altair.knowledge_bridge'::regclass AND contype='c';

-- Find failed inserts (they won't appear — check stderr)
```
