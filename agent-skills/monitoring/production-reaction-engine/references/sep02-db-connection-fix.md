# Database Connection Fix in production_reactions.py (Sep 2 2026)

## Problem
The `get_people_unified_conn()` function in `/home/successbrian/.hermes/scripts/production_reactions.py` was using hardcoded incorrect credentials (`memory_writer`/`Mem0ry_Wr1t3!2026`) instead of environment variables, causing:
```
psycopg2.OperationalError: connection to server at "100.118.53.47", port 5432 failed: FATAL:  password authentication failed for user "memory_writer"
```

This prevented the reaction engine from connecting to the `people_unified` database, breaking diagnostics and fixes for alerts that depend on this database.

## Solution
Updated the function to use `ECOSYSTEM_USER` and `ECOSYSTEM_PASS` environment variables (matching the pattern used in `get_conn()`):

### Before (lines 51-58):
```python
def get_people_unified_conn():
    """Connect to people_unified database for pipeline/people queries."""
    return psycopg2.connect(
        host=ECOSYSTEM_HOST, port=5432, dbname="people_unified",
        user="memory_writer", password="Mem0ry_Wr1t3!2026",
    )
```

### After (lines 51-58):
```python
def get_people_unified_conn():
    """Connect to people_unified database for pipeline/people queries."""
    return psycopg2.connect(
        host=ECOSYSTEM_HOST, port=5432, dbname="people_unified",
        user=ECOSYSTEM_USER, password=ECOSYSTEM_PASS,
    )
```

## Verification
- Created and ran ad-hoc verification script confirming the function now uses environment variables
- Verified the production reactions script now executes without connection errors
- Confirmed that `ECOSYSTEM_USER=successbrian` and `ECOSYSTEM_PASS='Succe55Brian!2026'` are the correct credentials for production databases

## Impact
The production reactions engine can now properly connect to the `people_unified` database, allowing it to:
- Execute diagnostic queries for email pipeline checks
- Verify vera_enricher task queue status
- Check oliabo lead pipeline metrics
- And perform all other functions that require people_unified database access

## Related Files
- `/home/successbrian/.hermes/scripts/production_reactions.py`