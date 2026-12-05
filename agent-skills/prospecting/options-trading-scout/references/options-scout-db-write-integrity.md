# Options Scout DB Write Integrity

Use this when the fallback workflow converts existing DB leads (for example, oliabo) into `options-scout` rows because primary social sources return no contactable prospects.

## Required write pattern

1. Select candidates from the source table with a valid personal email and a real name.
2. Exclude any candidate already represented by an `options-scout` email/person row.
3. Insert each person in a transaction and capture the inserted ID with `RETURNING id`; do not select the row later by name because existing records can share names.
4. Insert exactly one email row for each inserted person. Never reuse the same candidate email across multiple people.
5. Backfill `primary_email` using the expected email or an exact `person_id` predicate. Do not rely on an unscoped `UPDATE ... FROM people.emails` when a person can have multiple email rows; PostgreSQL may choose an arbitrary matching row.
6. Verify the exact inserted IDs, names, source, tags, status, email rows, and primary emails before reporting success.

## SQL shape

```sql
BEGIN;
INSERT INTO people.people (first_name,last_name,source,tags,status)
VALUES ('Fn','Ln','options-scout',ARRAY['options_trading'],'new')
RETURNING id;
INSERT INTO people.emails (person_id,email,source)
VALUES (:person_id,'email@example.com','options-scout')
ON CONFLICT DO NOTHING;
COMMIT;
```

For a batch, use a deterministic mapping table or explicit `VALUES` list and verify every returned ID. If a person has multiple email rows, set `primary_email` directly to the intended email:

```sql
UPDATE people.people
SET primary_email = 'email@example.com'
WHERE id = :person_id
  AND source = 'options-scout'
  AND primary_email IS DISTINCT FROM 'email@example.com';
```

## Pitfalls

- `ON CONFLICT DO NOTHING` does not prevent duplicate person rows or prevent the same email from being attached to multiple people.
- A name lookup after insertion is unsafe when the database already contains people with the same name.
- An unscoped `UPDATE ... FROM people.emails` can assign the wrong email to a person with multiple email rows.
- If a batch has already been written with wrong mappings, repair only the exact IDs before reporting; do not report the batch as correct merely because the email rows exist.
