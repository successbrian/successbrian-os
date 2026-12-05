# Options Trading Scout SQL Insertion Patterns (Oct 2026)

## Correct Transactional Pattern
The user-requested separate `psql -c` calls break ID continuity. Use this atomic pattern instead:

```sql
BEGIN;
WITH inserted_people AS (
  INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email)
  VALUES
    ('First', 'Last', 'options-scout', ARRAY['options_trading'], 'new', 'email@domain.com')
    -- Add more rows as needed: ('FN', 'LN', ...), ...
  RETURNING id, first_name, last_name, primary_email
)
INSERT INTO people.emails (person_id, email, source)
SELECT id, primary_email, 'options-scout' FROM inserted_people;
COMMIT;
```

## Critical Points
- **Never** use separate `psql -c` calls for person and email inserts - ID will be wrong
- **Always** use `WITH inserted_people AS ( ... RETURNING id )` to get the generated IDs
- **Use** `currval('people.people_id_seq')` only within the same transaction as the INSERT
- **Batch** all inserts in a single transaction for efficiency and consistency

## Email Validation Requirements
Always validate emails before insertion to avoid:
- Tracking domains: `sentry.io`, `mailgun.com`, `sendgrid.net`, `beehiiv.com`
- Corporate emails when personal email available
- Local-parts that are all digits, hashes, or <30% letters

## +tag Email Collision Handling
Git emails like `first.last+gh@gmail.com` can collide with canonical `first.last@gmail.com`:
- Always check BOTH raw email AND canonical (stripped +tag) for dedup
- Never strip +tag before dedup; if normalizing, re-run dedup on normalized form

## Name Recovery Priority
When git commits lack full names:
1. **Email local-part** (most reliable): `john.doe@gmail.com` → John Doe
2. **Git commit name** (only if multi-token and real-name-like)
3. **CamelCase splitting** (use ONLY if email method fails)

## Verification After Insertion
Never verify by checking `status='new'` (changes rapidly in enrichment loop). Verify using STABLE invariants:
- Row count in expected ID range
- `primary_email IS NOT NULL`
- `tags @> ARRAY['options_trading']`
- Email row count in `people.emails`