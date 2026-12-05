# Licensing Board Script Insert Troubleshooting

## Problem
Licensing board scripts may show "X new leads to insert" but ultimately insert 0 leads, indicating a failure in the INSERT operation despite successful lead extraction and dedup filtering.

## Common Causes
1. **Database connection timeouts** during the INSERT operation
2. **Transaction locks** or deadlocks in high-concurrency environments
3. **Schema mismatches** between script expectations and actual DB structure
4. **Permission issues** despite correct USER setup
5. **Silent trigger failures** in BEFORE INSERT triggers

## Diagnostic Pattern
Check the script output for:
```
Loaded [Y] existing emails for dedup
After email dedup: [Z] new leads to insert
[...]
INSERTED: [M]
```
When Z > 0 but M = 0, the failure occurs between dedup filtering and actual insert.

## Immediate Checks
1. **Verify DB connectivity** immediately before insert:
   ```python
   # Add this debug line before insert_leads() call
   cur.execute("SELECT 1")
   cur.fetchone()  # Should return (1,) if connected
   ```

2. **Check for silent errors** in the insert_leads() function:
   - Ensure connection.commit() is called
   - Verify no exceptions are being caught and ignored
   - Check that cursor is properly closed

3. **Monitor DB logs** for:
   - Connection timeout messages
   - Lock wait timeout exceeded
   - Trigger execution errors

## Prevention Strategies
### For Podcast RSS Scripts
- The script already uses bulk INSERT via temp table (resilient)
- Add explicit connection health check before insert

### For Licensing Board Scripts
- Most already use bulk INSERT pattern (verified in batch8/9)
- Add connection timeout parameters:
  ```python
  psycopg2.connect(
      host="/var/run/postgresql",
      dbname="ecosystem_central",
      user="successbrian",
      connect_timeout=15,
      options="-c statement_timeout=30000"  # 30s statement timeout
  )
  ```

## Recovery Procedure
When encountering insert failures:
1. **Do not** re-run immediately (may compound issues)
2. **Check** pg_stat_activity for stuck processes:
   ```sql
   SELECT * FROM pg_stat_activity 
   WHERE usename = 'successbrian' AND state = 'active';
   ```
3. **Kill** only stalled processes if necessary:
   ```sql
   SELECT pg_terminate_backend(pid)
   FROM pg_stat_activity
   WHERE usename = 'successbrian' AND state = 'idle in transaction';
   ```
4. **Verify** table is not locked:
   ```sql
   SELECT * FROM pg_locks WHERE relation = 'oliabo_leads'::regclass;
   ```
5. **Retry** with reduced batch size if issue was resource exhaustion

## Today's Observation (Aug 28 2026)
During testing of batch8_0827.py:
- Fetched 388 valid leads
- After business-name filter: 388 (0 rejected)
- Loaded 451,833 existing emails for dedup
- After email dedup: 3 new leads to insert
- **INSERTED: 0** (indicating insert failure despite healthy pipeline)

Recommended next step: Add explicit connection validation and statement timeout to licensing board scripts.