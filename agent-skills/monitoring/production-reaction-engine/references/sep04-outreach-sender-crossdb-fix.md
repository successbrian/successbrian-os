# Outreach Sender Cross-Database Reference Fix (Sep 4 2026)

## Problem
The `outreach_sender.py` script fails to send emails due to a cross-database reference error when updating email send counts.

## Symptoms
- `emails_sent_hour` metric = 0.0 (target 100.0)
- `email_engagement_hour` metric = 0.0 (target 5.0)
- `outreach.queue` shows high pending count (10k+) and increasing error count
- Error messages in `outreach.queue.error` column: "cross-database references are not implemented: \"lead_scraper.public.emails\"+"

## Root Cause
In `outreach_sender.py` line 337, the script attempts to update email send counts:
```sql
UPDATE lead_scraper.public.emails SET send_count = COALESCE(send_count, 0) + 1 WHERE person_id = %s
```

However, this query is executed using the `track_conn()` function which connects to the `ecosystem_central` database (via `ECOSYSTEM_CENTRAL_DSN`). The `lead_scraper.public.emails` table does not exist in the `ecosystem_central` database - it exists in the `lead_scraper` database.

PostgreSQL does not support cross-database references in a single query, causing the error:
```
psycopg2.OperationalError: cross-database references are not implemented
```

## Verification
1. Check error messages in the queue:
   ```sql
   SELECT id, email, error FROM outreach.queue WHERE status='error' ORDER BY id DESC LIMIT 5;
   ```

2. Verify table locations:
   ```sql
   -- In ecosystem_central database (should NOT find emails table in lead_scraper schema)
   \c ecosystem_central
   \d lead_scraper.public.emails  -- Will fail with "relation does not exist"
   
   -- In lead_scraper database (should find the table)
   \c lead_scraper
   \d public.emails  -- Should show the table structure
   ```

## Fix
Modify `outreach_sender.py` to use the correct database connection for the email update.

### Changes Needed
In the `send()` method around line 335-340:

**Before:**
```python
# Update email send count in lead_scraper database
cur2.execute(
    "UPDATE lead_scraper.public.emails SET send_count = COALESCE(send_count, 0) + 1 WHERE person_id = %s",
    (r["person_id"],),
)
```

**After:**
```python
# Update email send count in lead_scraper database
with leads_conn() as conn3, conn3.cursor() as cur3:
    cur3.execute(
        "UPDATE lead_scraper.public.emails SET send_count = COALESCE(send_count, 0) + 1 WHERE person_id = %s",
        (r["person_id"],),
    )
    conn3.commit()
```

### Explanation
- Use `leads_conn()` function (which connects to `people_unified` database via `PEOPLE_UNIFIED_DSN`) instead of reusing `track_conn()`
- The `leads_conn()` function is already defined in the script and used elsewhere for fetching recipients
- This ensures the query runs against the correct database where `lead_scraper.public.emails` actually exists

## Testing
After applying the fix, run a small test batch:
```bash
cd /home/successbrian/scripts
python3 outreach_sender.py send --limit 5 --campaign 1
```

Check results:
- Sent count should increase
- Error count should not increase for new sends
- Verify no "cross-database references" errors in queue

## Prevention
1. Always verify database connections match table locations when working with multiple schemas
2. Use environment variables (`PEOPLE_UNIFIED_DSN`, `ECOSYSTEM_CENTRAL_DSN`) consistently rather than hardcoding
3. Add database connection validation to CI/CD pipelines for scripts that access multiple databases