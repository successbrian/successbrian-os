# Database Permissions Model

## Two-Database Architecture

Oliabo scout cycles use two PostgreSQL databases with different auth methods.

### Database Map

| Database | Tables | Auth Method | Role |
|----------|--------|-------------|------|
| `people_unified` | `people`, `pipelines`, `emails` | Unix socket | `successbrian` |
| `ecosystem_central` | `lead_scraper.oliabo_leads`, `agent_reports` | TCP 127.0.0.1 | `memory_writer` |

## people_unified Auth

```python
# Unix socket auth - no password needed
subprocess.run(['psql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c', sql])
```

- Uses PostgreSQL peer auth via Unix socket
- `successbrian` role has INSERT/SELECT/UPDATE on `people_unified` tables
- No password required when connecting via local socket

## ecosystem_central Auth

```python
# TCP auth with PGPASSWORD in env dict
env = {"PGPASSWORD": "Mem0ry_Wr1t3!2026"}
subprocess.run(['psql', '-h', '127.0.0.1', '-U', 'memory_writer', '-d', 'ecosystem_central', '-c', sql],
               capture_output=True, text=True, timeout=15, env=env)
```

- `lead_scraper.oliabo_leads` is owned by `postgres`
- INSERT/SELECT granted to `memory_writer`, NOT `successbrian`
- `successbrian` gets `permission denied for table oliabo_leads` on this DB
- Password contains `!` which breaks bash `export PGPASSWORD` — always use Python `env` dict

## Why Two Roles?

The permission model is split by design:
- `successbrian` = primary app user, full access to `people_unified`
- `memory_writer` = dedicated writer for `ecosystem_central.lead_scraper.*` tables
- `postgres` = superuser, owns all tables

## Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `permission denied for table oliabo_leads` | Using `successbrian` on ecosystem_central | Use `memory_writer` role |
| `password authentication failed` | Using `!` in bash export | Use Python `env` dict instead |
| `cross-database references are not implemented` | Querying across DBs | Connect to target DB directly |
| `role "successbrian" does not exist` | Wrong database | Connect to correct DB first |

## PGPASSFILE Alternative

If env dict approach fails, use PGPASSFILE:
```python
with open('/tmp/pgpass', 'w') as f:
    f.write('127.0.0.1:5432:ecosystem_central:memory_writer:Mem0ry_Wr1t3!2026\n')
os.chmod('/tmp/pgpass', 0o600)
env = {'PGPASSFILE': '/tmp/pgpass'}
```
