# Cron-Mode PostgreSQL Connection Patterns

## The Two-Role Split (verified Jul 15, 2026)

Scouts use two PostgreSQL databases with different roles:

| Database | User | Auth Method | Connection Pattern |
|----------|------|-------------|------------------|
| `people_unified` | `successbrian` | Unix socket peer auth | `psql -U successbrian -d people_unified` (no `-h`) |
| `ecosystem_central` | `memory_writer` | TCP + password | `psql -h localhost -U memory_writer -d ecosystem_central` with `PGPASSFILE=/home/successbrian/.pgpass` |

## Connection Patterns That Work

### For people_unified (successbrian - Unix socket)
```python
import subprocess

# No password needed - peer auth via Unix socket
r = subprocess.run(
    ['psql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c', sql],
    capture_output=True, text=True, timeout=15
)
# Works immediately if running as successbrian user
```

### For ecosystem_central (memory_writer - TCP with password)

**Option A: PGPASSFILE (preferred for read-heavy ops)**
```python
import subprocess, os

env = os.environ.copy()
env['PGPASSFILE'] = '/home/successbrian/.pgpass'  # Full path required

r = subprocess.run(
    ['psql', '-h', 'localhost', '-U', 'memory_writer', '-d', 'ecosystem_central', '-c', sql],
    capture_output=True, text=True, timeout=30, env=env
)
```

**Option B: Inline PGPASSWORD (works when PGPASSFILE fails)**
```python
import subprocess, os

env = os.environ.copy()
env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'  # Memory_writer password

r = subprocess.run(
    ['psql', '-h', 'localhost', '-U', 'memory_writer', '-d', 'ecosystem_central', '-c', sql],
    capture_output=True, text=True, timeout=30, env=env
)
```

## Why These Patterns Matter

1. **`successbrian` has no password** - connecting with `-h 127.0.0.1` forces TCP auth and fails silently
2. The `!` in `Mem0ry_Wr1t3!2026` breaks shell heredocs - subprocess env var avoids this
3. `~/` expansion doesn't work under Hermes cron - use full `/home/successbrian/.pgpass` path
4. Socket auth (`-h` omitted) is faster and more reliable for local queries

## PG Column Name Reminder

The `agent_reports` table uses these column names (NOT the old ones):
- `agent_name` (NOT `agent_id`)
- `summary` (TEXT)
- `details` (JSONB, NOT `report_data`)
- `report_type` (TEXT)
- `created_at` (TIMESTAMPTZ, defaults to NOW())

## Single Quote Escaping for JSON in SQL

```python
# Before interpolating JSON into SQL string
detail = json.dumps(data)
escaped = detail.replace("'", "''")  # Prevents syntax errors on names like O'Brien

sql = f"INSERT INTO lead_scraper.agent_reports (details) VALUES ('{escaped}'::jsonb);"
```

## Timeout Handling for Large Inserts

Large batch inserts (5,000+ rows) may take >30s. The PostgreSQL server continues work even if the psql client times out. Always verify results independently:

```python
# After timeout, verify the insert actually happened
verify = subprocess.run(
    ['psql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c', 
     "SELECT COUNT(*) FROM people.people WHERE source = 'npi_fresno';"],
    capture_output=True, text=True, timeout=15
)
# If count jumped, the timeout insert succeeded
```