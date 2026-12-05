# MLM Query Pitfall - SQL ILIKE Syntax Error (Jul 20, 2026)

## Issue Discovered

During the autonomous cycle execution, the MLM consultant count returned 0 instead of the expected 8 leads. Investigation revealed a syntax typo in the SQL query.

## The Bug

**Wrong query (returns 0):**
```sql
p.occupation IL LIKE '%arbonne%'  -- Space between IL and LIKE
```

**Correct query (returns expected results):**
```sql
p.occupation ILIKE '%arbonne%'    -- No space: ILIKE is one keyword
```

## Root Cause

PostgreSQL interprets `IL LIKE` (with space) as two separate tokens:
- `IL` is parsed as an alias or column reference
- `LIKE` is left unmatched as a standalone keyword

The query executes without error because it's valid SQL syntax, but it matches zero rows.

## Detection Pattern

If any ILIKE-based count query unexpectedly returns 0:
1. Check for accidental spaces in ILIKE keyword
2. Test a single ILIKE clause in isolation
3. Verify with known data (e.g., test with `ILIKE '%Fresno%'` if Fresno leads exist)

## Prevention

Always write `ILIKE` as a single word. When copying queries from notes or other sources, verify the operator hasn't been split by line breaks or editing.

## Recovery

Re-run the corrected query. The verified MLM consultant query for oliabo_fresno is documented in `verified-mlm-query-patterns.md`.