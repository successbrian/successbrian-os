# PGPASSFILE Pattern for Ecosystem Central Connections

The `memory_writer` password `Mem0ry_Wr1t3!2026` contains `!` which triggers bash history expansion in shell. This makes `PGPASSWORD=... psql` unreliable — it fails intermittently even with single quotes.

## The PGPASSFILE Pattern (Reliable)

```bash
# 1. Write the pgpass file (use write_file tool, not echo/heredoc)
# Content format: host:port:database:user:password
# e.g. 127.0.0.1:5432:ecosystem_central:memory_writer:Mem0ry_Wr1t3!2026

# 2. Set proper permissions
chmod 600 /tmp/pgpass_file

# 3. Use it
PGPASSFILE=/tmp/pgpass_file psql -h 127.0.0.1 -p 5432 -U memory_writer \
  -d ecosystem_central -tA -c "SELECT COUNT(*) FROM lead_scraper.oliabo_leads;"
```

## Python subprocess Pattern (Also Reliable)

```python
import subprocess, os
env = os.environ.copy()
env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
# os.environ avoids bash entirely — no shell interpolation
r = subprocess.run(['psql', '-h', '127.0.0.1', '-U', 'memory_writer',
                   '-d', 'ecosystem_central', '-tA', '-c', sql],
                  capture_output=True, text=True, timeout=15, env=env)
```

## Dual-DB Connection Pattern

Atlanta scouts need two database connections:

| Database | Host | User | Method | Purpose |
|----------|------|------|--------|---------|
| `people_unified` | `/var/run/postgresql` (Unix socket) | `successbrian` | Direct (no password) | Insert reads/writes for lead data |
| `ecosystem_central` | `127.0.0.1:5432` (TCP) | `memory_writer` | PGPASSFILE or Python env | Lead inventory, agent reports |

This is important because `people_unified` uses a local Unix socket (faster, no password) while `ecosystem_central` uses TCP with a password. Trying to connect to `ecosystem_central` via Unix socket will fail — `memory_writer` is only configured for TCP.
