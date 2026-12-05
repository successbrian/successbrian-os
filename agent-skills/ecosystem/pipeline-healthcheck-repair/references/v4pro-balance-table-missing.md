# V4Pro Balance Table Missing — 2026-10-28

## Problem
`successbrian_os.v4pro_balance_history` table was absent from `ecosystem_central`. The `v4pro-state-checker` cron job (every 30 min) ran with cron state `ok` and `last_error: None` while the actual script was failing silently.

## Why Cron Reported Success
The cron job (`v4pro-state-checker`) has `no_agent: true` — it runs the script and reports its exit code. The script's `write_table()` function raises `RuntimeError` on psql failure, which causes `sys.exit(1)` at line 97. However, the cron job's `last_error` field showed `None` and status `ok` — suggesting Hermes cron may not propagate the error correctly for `no_agent` script jobs, or the error was lost in delivery.

## Detection
```sql
-- Verify table exists in the correct database
SELECT * FROM successbrian_os.v4pro_balance_history ORDER BY id DESC LIMIT 5;
-- If table doesn't exist: CREATE TABLE IF NOT EXISTS
```

## Fix
```sql
CREATE TABLE IF NOT EXISTS successbrian_os.v4pro_balance_history (
    id SERIAL PRIMARY KEY,
    checked_at TIMESTAMPTZ DEFAULT NOW(),
    available BOOLEAN NOT NULL,
    usd DECIMAL(10,2) NOT NULL,
    source TEXT NOT NULL
);
```

## Prevention
1. Always check table existence before declaring a monitoring tool broken — it may have been dropped
2. Verify cron job output, not just cron state, by running the script manually
3. When a cron job runs every 30 min with zero data for multiple hours, suspect the target table

## Schema (for recreation)
```sql
CREATE TABLE successbrian_os.v4pro_balance_history (
    id SERIAL PRIMARY KEY,
    checked_at TIMESTAMPTZ DEFAULT NOW(),
    available BOOLEAN NOT NULL,
    usd DECIMAL(10,2) NOT NULL,
    source TEXT NOT NULL
);
```
