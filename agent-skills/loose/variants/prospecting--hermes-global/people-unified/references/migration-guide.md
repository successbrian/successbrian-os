# Cross-Database Migration Techniques

## Problem
PostgreSQL does not support cross-database queries. When migrating from the old `ecosystem_central` to the new `people_unified`, you need a bridge.

## Technique 1: Python Script with psycopg2 (Preferred)
Connect to both databases in a Python script. Use Unix socket for local (`successbrian` user, no password) and TCP for remote.

```python
OLD = {"host": "127.0.0.1", "port": 5432, "dbname": "ecosystem_central", 
       "user": "memory_writer", "password": "Mem0ry_Wr1t3!2026"}
NEW = {"host": "/var/run/postgresql", "port": 5432, "dbname": "people_unified", 
       "user": "successbrian"}
```

## Technique 2: Subprocess with psql
Use when permissions differ between databases (e.g. `lead_dossiers` owned by `gamma_fleet`).

```python
import subprocess
def old_q(sql):
    r = subprocess.run(["sudo","-u","postgres","psql","-d","ecosystem_central","-t","-A","-c",sql],
        capture_output=True, text=True, timeout=60)
    return [line for line in r.stdout.strip().split('\n') if line.strip()] if r.stdout.strip() else []

def new_x(sql):
    subprocess.run(["psql","-U","successbrian","-d","people_unified","-c",sql],
        capture_output=True, timeout=30)
```

## Name Matching Strategy
After Phase 1 migration, link records by matching `first_name + last_name` (lowercased):
```python
name_map = {}
for line in people:
    parts = line.split('|')
    if len(parts) >= 3:
        key = ((parts[1] or '').lower().strip(), (parts[2] or '').lower().strip())
        name_map[key] = parts[0]
```

## Email Fallback Matching
When name matching fails, try matching by email address (unique, reliable):
```python
# Dump old emails to file, then match in new DB
SELECT DISTINCT email FROM old_table WHERE condition
# Then for each email:
SELECT id, person_id FROM people.emails WHERE email = '{escaped_email}' LIMIT 1
```

## Batch INSERT for Performance
Individual row inserts are ~100x slower than batch:
```python
batch_size = 500
for i in range(0, len(values), batch_size):
    batch = values[i:i+batch_size]
    new_x(f"INSERT INTO table (cols) VALUES {','.join(batch)} ON CONFLICT DO NOTHING;")
```

## A2A Hub Agent Registration
```bash
# Register (one time)
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/register","id":1,
       "params":{"agentId":"agent-name","role":"role","host":"alpha"}}'

# Heartbeat (every 2 min)
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/heartbeat","id":1,
       "params":{"agent_id":"agent-name","status":"active"}}'
```
Note: `register` uses `agentId` (capital I). `heartbeat` uses `agent_id` (lowercase).
