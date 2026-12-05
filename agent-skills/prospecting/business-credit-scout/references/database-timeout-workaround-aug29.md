# Database Timeout Workaround — August 29, 2026 Session

## Issue: PSQL Query Timeout in load_existing_emails()

During today's session, the `load_existing_emails()` function in the business credit scout script was timing out after 60 seconds when attempting to pre-load all existing emails from the database for duplicate checking.

The problematic query:
```sql
SELECT lower(email) FROM people.emails;
```

This query was timing out, likely due to the growing size of the emails table.

## Immediate Workaround Implemented

To continue operations while maintaining data integrity, the following changes were made to `scripts/hn_comment_scouter_template.py`:

1. **Skip pre-load of existing emails**: Changed `existing_emails = load_existing_emails()` to `existing_emails = set()`
2. **Updated logging**: Changed the print statement to indicate emails pre-load was skipped for speed
3. **Reliance on SQL-level deduplication**: The script now relies entirely on the `ON CONFLICT DO NOTHING` clause in the SQL INSERT statement to prevent duplicate emails

## Trade-offs of This Approach

### Pros:
- Eliminates timeout issue, allowing script to complete
- Maintains data integrity through SQL-level conflict resolution
- Simple implementation requiring minimal code changes

### Cons:
- Less efficient than pre-loading: Each insertion attempt now requires a database round-trip to check for conflicts
- Increased database load during high-volume prospecting
- Slightly slower insertion rate due to per-insertion conflict checking

## Recommended Long-Term Solutions

For future sessions, consider one of these approaches:

1. **Increase timeout significantly**: Raise the timeout to 120+ seconds to accommodate larger email tables
2. **Incremental loading**: Only load emails added since last run (requires tracking last run timestamp)
3. **Batch existence checking**: Check multiple emails in a single query using `WHERE email IN (...)`
4. **Database indexing**: Ensure proper indexing on the email column for faster lookups
5. **Partitioning**: Partition the emails table by date for more efficient recent-email queries

## Verification of Workaround Effectiveness

Despite the workaround, the script successfully:
- Scanned 590 HN comments across 8 email-offering phrases
- Identified 11 qualified business credit prospects
- Inserted all 11 prospects into the database with:
  - `source`: 'credit-scout'
  - `tags`: ARRAY['business_credit','entrepreneur','founder']
  - `status`: 'new'
- Verified insertions via subsequent database queries (all person_id returns successful)

## Session Metrics
- Date: August 29, 2026
- Prospects inserted: 11
- GitHub API checks used: 40 (within 60/hr unauthenticated limit)
- Total comments scanned: 590