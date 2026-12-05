# NPI Insert Silent Failure — Aug 13, 2026

## Symptom
NPI discovery script reports `140 new leads` but pipeline count stays unchanged. No errors. Inserts appear to succeed but nothing persists.

## Root Cause
`INSERT ... ON CONFLICT DO NOTHING RETURNING id` via `psql` subprocess returns **empty string** on conflict, not an error. The script's success check `if not result.startswith('ERROR')` treats empty string as success and increments the counter.

## Actual Behavior
- NPI API returns valid providers (e.g., `ROBYN AGNEW` — obstetrics, Fresno)
- `person_exists()` check returns 0 (not found)
- `INSERT ... RETURNING id` returns `""` (empty string) due to conflict
- Script increments counter anyway
- Database rowcount stays the same

## Why Conflicts Occur
Likely triggers, rules, or permissions on `people.people` that silently reject inserts. Could also be a case-sensitivity issue in the dedup logic that makes `person_exists()` miss existing rows, causing conflicts on unique indexes.

## Fix Pattern
```python
# Before insert
before = int(pg("SELECT COUNT(*) FROM people.pipelines WHERE pipeline='oliabo_atlanta';"))

# Insert
result = pg(sql)  # may return "" on conflict

# After insert  
after = int(pg("SELECT COUNT(*) FROM people.pipelines WHERE pipeline='oliabo_atlanta';"))
new_rows = after - before

if new_rows > 0:
    print(f"Inserted {new_rows} new leads")
else:
    print("No new inserts — likely conflicts")
```

## Verification Command
```sql
-- Check if a specific NPI provider made it in
SELECT p.id FROM people.people p 
JOIN people.pipelines pl ON p.id=pl.person_id 
WHERE pl.pipeline='oliabo_atlanta' 
  AND LOWER(p.first_name)='robyb' 
  AND LOWER(p.last_name)='agnew';
-- Expected: 1 row if inserted, 0 rows if not
```

## Status
Unresolved — requires checking triggers/rules on `people.people` and verifying unique constraints.
