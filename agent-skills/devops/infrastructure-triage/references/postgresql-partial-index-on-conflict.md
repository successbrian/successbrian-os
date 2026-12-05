# PostgreSQL Partial Unique Index ON CONFLICT Fix

## Symptom
```
Postgres error: there is no unique or exclusion constraint matching the ON CONFLICT specification
```

The error fires even though a UNIQUE index exists on the columns.

## Root Cause
The unique index is a **partial index** with a WHERE clause:
```sql
CREATE UNIQUE INDEX idx_marketplace_listings_source_url 
ON marketplace_listings (source, url) 
WHERE url IS NOT NULL AND url <> '';
```

PostgreSQL requires the ON CONFLICT clause to include the **exact index predicate** when targeting a partial unique index.

## Fix
Include the WHERE predicate in the ON CONFLICT:
```sql
-- WRONG (fails on partial index):
ON CONFLICT (source, url) DO UPDATE SET ...

-- RIGHT (matches partial index predicate):
ON CONFLICT (source, url) WHERE url IS NOT NULL AND url <> '' DO UPDATE SET ...
```

## Verification
```sql
-- Check if the unique constraint is partial
SELECT indexname, indexdef 
FROM pg_indexes 
WHERE tablename = 'your_table' AND indexname LIKE '%unique%';
```

## Real Case (Aug 2026)
`marketplace_listings` table in `ecosystem_central` had partial unique index on `(source, url) WHERE url IS NOT NULL AND url <> ''`. The dealsdesk agent's INSERT...ON CONFLICT without the WHERE predicate failed silently, flooding logs.
