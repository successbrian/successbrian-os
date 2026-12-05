# PostgreSQL PSQL Quoting Pitfalls (Nov 25 2026)

## The Problem
When running psql commands from `execute_code` (Python sandbox), shell quoting creates unresolvable syntax errors:

```python
# BROKEN: f-string with single quotes inside psql breaks syntax
sql = f"SELECT column_name FROM information_schema.columns WHERE table_name='deals'"
cmd = f"PGPASSWORD='{pw}' psql -h localhost -U altair -d {db} -t -A -c \"{sql}\""
# Result: SyntaxError — unterminated string literal from nested quotes
```

The `execute_code` sandbox uses Python's f-string which conflicts with psql's single-quote SQL syntax.

## The Fix: subprocess.run with env dict (ONLY working pattern)

```python
import subprocess, os

with open('/home/successbrian/.pgpass') as f:
    line = f.read().strip().split('\n')[0]
pw = line.split(':')[3]

def run(sql, db='ecosystem_central'):
    cmd = ['psql', '-h', 'localhost', '-U', 'altair', '-d', db, '-t', '-A', '-c', sql]
    env = dict(os.environ)
    env['PGPASSWORD'] = pw
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    return r.stdout.strip() if r.returncode == 0 else f"ERROR: {r.stderr.strip()[:200]}"

# Usage — no quoting issues at all
print(run("SELECT column_name FROM information_schema.columns WHERE table_name='deals' ORDER BY ordinal_position"))
print(run("SELECT * FROM knowledge_bridge ORDER BY id DESC LIMIT 5"))
```

## Why this works
- `subprocess.run([...])` bypasses shell entirely — no quote escaping needed
- `env dict` sets PGPASSWORD without inline `-c` argument
- SQL strings use standard Python double-quote delimiters — SQL single quotes work naturally
- Error handling: check `r.returncode` for psql failures (syntax errors, missing tables, etc.)

## When to use this pattern
- ALWAYS when running psql from `execute_code` or cron Python scripts
- NEVER use `PGPASSWORD='...' psql -c "..."` f-string pattern
- NEVER use `python3 -c "..."` for psql commands
- ALWAYS write SQL queries as Python strings, pass to subprocess.run

## Multi-command workaround
For complex queries that need shell pipes or heredocs, write to a temp .sql file:
```python
# Step 1: Write SQL to temp file
with open('/tmp/query.sql', 'w') as f:
    f.write("SELECT * FROM knowledge_bridge WHERE created_at >= NOW() - INTERVAL '24 hours'")

# Step 2: Run psql reading from file
cmd = ['psql', '-h', 'localhost', '-U', 'altair', '-d', 'ecosystem_central', '-f', '/tmp/query.sql', '-t', '-A']
r = subprocess.run(cmd, capture_output=True, text=True, env=env)
```

## Related
- See `cron-python-execution-constraints.md` in cron-llm-driven-jobs for execute_code limitations
- See `dynamic-json-insert-cron.md` in ecosystem-health-check for JSONB insert patterns