# PostgreSQL TCP Connection Pattern for Python Agents

When a systemd-managed Python agent needs to write to PostgreSQL on the same host, **always use TCP (127.0.0.1:5432)** — not Unix socket.

## Why

The default `pg_hba.conf` line for local connections is:
```
local   all   all   peer
```

This requires the system user to match the PostgreSQL user. When running as `successbrian` and connecting as `postgres`, peer auth fails with:
```
FATAL:  Peer authentication failed for user "postgres"
```

TCP connections on 127.0.0.1 use `trust` (no password), so they work from any system user.

## Working Connection (psycopg2)

```python
import psycopg2
conn = psycopg2.connect(
    host="127.0.0.1",
    port=5432,
    dbname="ecosystem_central",
    user="postgres",
)
```

## Working psql CLI fallback

```python
import subprocess
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "postgres",
     "-d", "ecosystem_central", "-c", sql, "-A", "-t"],
    capture_output=True, text=True, timeout=30,
)
```

## Direct CLI check

```bash
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "SELECT 1;"
```
