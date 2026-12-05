# PostgreSQL Transaction Behavior in Health Scout Inserts

## Problem
When inserting multiple people+emails to `people_unified` via `psql -c "stmt1; stmt2; stmt3;"`,
a typo in a single statement (e.g., `people.emoss` instead of `people.emails`) causes
**the entire batch to roll back**, losing all successful inserts.

## Cause
`psql -c` with multiple statements delimited by semicolons runs them in a SINGLE implicit
transaction. PostgreSQL atomicity guarantees: if any statement fails, all changes from all
statements are rolled back.

The error is logged but only the failing statement's error appears in output, masking the
fact that earlier successful statements (e.g., "INSERT 0 1") were rolled back.

## Example (Sep 18 2026 Health Scout Session)
```bash
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
INSERT INTO people.emails (...);   -- OK
INSERT INTO people.emails (...);   -- OK  
INSERT INTO people.emoss (...);    -- TYPO → ERROR
INSERT INTO people.emails (...);   -- Never runs
..."
```

**Output showed:**
```
INSERT 0 1
INSERT 0 1
ERROR: relation "people.emoss" does not exist
```

But ALL inserts were rolled back. Zero emails actually stored in DB.

## Fix
Use separate `psql` calls per statement, OR use a shell loop, OR wrap in `BEGIN;...COMMIT;`
with error handling.

### Recommended: Separate Calls
```bash
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT..."
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT..."
```

### Recommended: Shell Loop with Individual Calls
```bash
for row in "pid1 email1" "pid2 email2"; do
  set -- $row
  psql -h /var/run/postgresql -U successbrian -d people_unified -c \
    "INSERT INTO people.emails (person_id,email,source) VALUES ($1,'$2','health-scout') ON CONFLICT DO NOTHING;"
done
```

### NOT Recommended: Multiple statements in one -c
```bash
# BAD — single implicit transaction, one failure kills all
psql ... -c "INSERT ...; INSERT ...; INSERT ...;"
```

## Verification
After batch inserts, verify with:
```sql
SELECT person_id, email FROM people.emails 
WHERE person_id IN (id1,id2,...) ORDER BY person_id;
```
If zero rows, the batch rolled back silently.
