# Fallback Global-Dedup Pattern

Use this when the primary options/covered-call/wheel sources are blocked or exhausted and an existing lead database is used as a fallback.

## Decision rule

1. Fresh external contact with no global email match: insert a new `options-scout` person and email row.
2. Existing person with a contact email but no `options_trading` tag: update that existing person in place; do not create a second person row.
3. Email already belongs to another person: stop and resolve identity before writing. Never attach one email to two people merely to satisfy a source count.
4. If a downstream system requires a separate source row, use an explicit mapping/provenance table or get a deliberate identity-resolution decision. Do not silently duplicate the person/email.

## Preflight query

Before selecting a fallback candidate, check both the target source and the global email table:

```sql
SELECT p.id, p.first_name, p.last_name, p.source, p.tags, e.email
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.source = 'forex-scout'
  AND p.tags @> ARRAY['trading']::text[]
  AND e.email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$'
  AND NOT EXISTS (
    SELECT 1
    FROM people.people op
    WHERE op.source = 'options-scout'
      AND lower(op.first_name) = lower(p.first_name)
      AND lower(op.last_name) = lower(p.last_name)
  )
ORDER BY p.created_date DESC NULLS LAST
LIMIT 10;
```

This is only the name/source prefilter. Add a global-email check before any insert:

```sql
SELECT person_id, email
FROM people.emails
WHERE lower(email) = lower(:candidate_email);
```

If the candidate is an existing person, the email will normally be present; that is the signal to update the existing person rather than insert a duplicate.

## Safe update for an existing person

```sql
UPDATE people.people
SET tags = array_append_unique(COALESCE(tags, ARRAY[]::text[]), 'options_trading'),
    sources = array_append_unique(COALESCE(sources, ARRAY[]::text[]), 'options-scout')
WHERE id = :person_id;
```

Use the database's actual array-append helper if available; otherwise perform a transactional read/modify/write and verify the final array. Preserve the original source and source-specific evidence in `sources` or `extra_data` instead of overwriting provenance.

## Verification

Verify exact IDs and global email ownership:

```sql
SELECT id, first_name, last_name, source, tags, status, primary_email
FROM people.people
WHERE id = :person_id;

SELECT person_id, email, source
FROM people.emails
WHERE lower(email) = lower(:email);

SELECT lower(email), count(DISTINCT person_id) AS people_count
FROM people.emails
WHERE lower(email) = lower(:email)
GROUP BY lower(email);
```

Require `people_count = 1` for a normal insert. Report a fallback batch as adjacent trading leads unless the source evidence specifically mentions options, covered calls, or wheel strategy.

## 2026-09-11 lesson

A fallback run selected existing `forex-scout` trading leads by excluding only `options-scout` name/email rows. That allowed the same emails to be attached to new `options-scout` person rows. The durable fix is a global-email ownership check and an in-place tag/provenance update for existing identities.
