# Ad-hoc DB Verification Pattern for General Scout Sessions

## Problem
When writing ad-hoc Python scripts to verify General Scout lead data in cron/background mode, calling `psql` via `subprocess.run()` fails if you pass `PGPASSWORD` as a command argument.

## Solution
Use `env=` parameter to inject `PGPASSWORD` into subprocess environment:

```python
import os, subprocess

DB_ENV = os.environ.copy()
DB_ENV["PGPASSWORD"] = "Writer2026X"

def psql(sql, db="ecosystem_central"):
    r = subprocess.run(
        ["psql", "-h", "100.118.53.47", "-U", "memory_writer",
         "-d", db, "-tAc", sql],
        capture_output=True, text=True, env=DB_ENV
    )
    return r.stdout.strip() if r.returncode == 0 else f"ERR: {r.stderr.strip()}"
```

**Why this fails**: `subprocess.run(['PGPASSWORD=Writer2026X', 'psql', ...])` causes `FileNotFoundError: 'PGPASSWORD=Writer2026X'` because Python treats the first list element as the executable name. Shell environment variable syntax only works in actual shell sessions (bash/pty), not in `subprocess.run()` with `shell=False` (the default).

## Usage Example
```python
# Verify 3 leads inserted
r = psql("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE source='general-scout:podcast-rss-fresh-professional-sep18';")
assert r == '3', f"Expected 3 leads, got {r}"
```

## Notes
- DB connection: TCP to `100.118.53.47:5432`, user `memory_writer`, db `ecosystem_central`
- `psql` is a CLI tool, not a Python library. There is no `psycopg2.connect()` shortcut in cron-mode Python that can import subprocess.
- For schema verification before trusting SQL: see `postgres-database-verification` skill (3-step preflight: connect → \dt → \d)
