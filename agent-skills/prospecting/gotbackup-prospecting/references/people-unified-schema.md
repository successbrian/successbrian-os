# people_unified Schema — Key Facts for Got Backup Queries

## The `profession` column DOES NOT EXIST

The `people.people` table in `people_unified` does NOT have a `profession` column. Queries like `WHERE profession ILIKE '%nurse%'` will fail.

## Actual Schema (relevant columns)

```
id             | integer
first_name     | text
last_name      | text
source         | text
sources        | ARRAY
city           | text
state          | text
country        | text
primary_email  | text
lead_score     | smallint
tags           | ARRAY          <-- THIS is where professions live
deceased       | boolean
birthdate      | date
```

## How to Query by Profession

Use array containment on the `tags` column:

```sql
-- Nurses
SELECT COUNT(*) FROM people.people WHERE 'nurse' = ANY(tags);

-- Teachers
SELECT COUNT(*) FROM people.people WHERE 'teacher' = ANY(tags);

-- Multiple professions
SELECT COUNT(*) FROM people.people 
WHERE tags && ARRAY['nurse', 'teacher', 'realtor', 'pastor'];
```

## Why Queries Still Time Out

Even with correct syntax, queries against 203M rows with array containment time out at 30s because:
1. No GIN index on the `tags` array column
2. 389K dead tuples (last autovacuum Aug 1 — 11 days stale)
3. Sequential scan required for unindexed array operations

## Fix Attempts

- `VACUUM (ANALYZE, VERBOSE) people.people` — kicked off as background process during Cycle #361
- Check status before attempting queries in future cycles
- If vacuum completes and queries still timeout, consider creating a GIN index: `CREATE INDEX CONCURRENTLY idx_people_tags ON people.people USING GIN(tags);`
- Note: `CREATE INDEX CONCURRENTLY` on 203M rows will take hours

## Workaround Until Fixed

The `lead_scraper.public.oliabo_leads` table has 1,049 fresh MLM/Wellness candidates — use that as the primary source. nurse/teacher/real-estate-agent queries from people_unified are blocked until the vacuum/index situation is resolved.
