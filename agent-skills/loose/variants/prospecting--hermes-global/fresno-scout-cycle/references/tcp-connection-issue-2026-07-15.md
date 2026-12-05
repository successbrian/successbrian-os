# TCP Connection Issue - July 15, 2026

## Problem
`pg_tcp()` function for inserting agent reports into `ecosystem_central` via TCP connection failed with FATAL error:

```
psql: error: connection to server at "127.0.0.1", port 5432 failed: FATAL
```

## Context
- Cycle script uses `memory_writer` role with `PGPASSFILE=/home/successbrian/.pgpass`
- Connection succeeded for queries earlier in previous cycles
- Unix socket connection to ecosystem_central WORKS (verified: 379 rows in agent_reports)
- Error occurred at Step 7 (DB agent report insert)

## Workaround Verified
Use Unix socket for ANY operation on ecosystem_central:

```python
# This works for queries:
subprocess.run(
    ["psql", "-U", "successbrian", "-d", "ecosystem_central", "-t", "-A", "-c", sql],
    ...
)

# This fails (TCP + memory_writer):
subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central", ...],
    env={"PGPASSFILE": "/home/successbrian/.pgpass"},
    ...
)
```

## Resolution Strategy
1. Primary reporting should use A2A `message/send` (hub delivery works)
2. DB logging should fall back to Unix socket if TCP fails
3. Investigate memory_writer credentials in .pgpass file

## Impact
- No data loss (reports delivered via A2A)
- Cycle completed successfully despite DB logging failure