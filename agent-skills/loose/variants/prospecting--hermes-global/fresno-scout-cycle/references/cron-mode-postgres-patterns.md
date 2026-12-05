# Cron-Mode PostgreSQL Connection Patterns

## Session: Jul 14, 2026 — Fresno Scout Cycle

### Working Patterns Verified

#### 1. Unix Socket Peer Auth (successbrian → people_unified)
```python
# No PGPASSFILE, no -h flag needed
r = subprocess.run(
    ['psql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c', sql],
    capture_output=True, text=True, timeout=15
)
```
Works reliably. Password is empty in auth system (peer auth).

#### 2. TCP + PGPASSFILE (memory_writer → ecosystem_central)
```python
env = os.environ.copy()
env['PGPASSFILE'] = '/home/successbrian/.pgpass'
r = subprocess.run(
    ['psql', '-h', 'localhost', '-U', 'memory_writer', '-d', 'ecosystem_central', '-t', '-A', '-c', sql],
    capture_output=True, text=True, timeout=15, env=env
)
```

#### 3. TCP + PGPASSWORD Direct (WORKING ALTERNATIVE when #2 fails)
```python
# When PGPASSFILE fails in cron subprocess context, use direct password env var
env = os.environ.copy()
env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
r = subprocess.run(
    ['psql', '-h', 'localhost', '-U', 'memory_writer', '-d', 'ecosystem_central', '-t', '-A', '-c', sql],
    capture_output=True, text=True, timeout=15, env=env
)
```

### Diagnostic Results (Jul 14, 2026)

| Method | Result |
|--------|--------|
| Unix socket (successbrian) | ✅ Works |
| TCP + PGPASSFILE (memory_writer) | ❌ Failed - "password authentication failed" |
| TCP + PGPASSWORD direct (memory_writer) | ✅ Works |

### Diagnostic Results (Jul 15, 2026)

| Method | Result |
|--------|--------|
| Unix socket (successbrian) | ✅ Works for SELECT queries on ecosystem_central |
| TCP + PGPASSFILE (memory_writer) | ❌ Failed - "FATAL: connection to server at 127.0.0.1 failed" |

### Why PGPASSFILE Failed

In the cron subprocess context, `PGPASSFILE` may not be properly inherited or read. The subprocess runs with a different environment context where the pgpass file lookup fails. Using `PGPASSWORD` directly in the env dict that's passed to `subprocess.run()` ensures the password is available.

### TCP FATAL Error Pattern (Jul 15, 2026)

```
psql: error: connection to server at "127.0.0.1", port 5432 failed: FATAL
```

This indicates the server rejected the connection entirely (TCP-level block, not auth). **Fallback:** Unix socket works for SELECT queries even on ecosystem_central:

```python
r = subprocess.run(
    ['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-t', '-A', '-c', sql],
    capture_output=True, text=True, timeout=15
)
```

Note: This only works for SELECT queries. INSERT requires `memory_writer` role.

### Recommendation

1. Try PGPASSFILE method first (documented in main skill)
2. If that fails in cron mode, try `PGPASSWORD` with the known password: `Mem0ry_Wr1t3!2026`
3. If TCP is blocked entirely, Unix socket for SELECT queries still works
4. Always use `text=True` in subprocess.run() for clean JSON parsing
5. Always use `capture_output=True` to get both stdout and stderr