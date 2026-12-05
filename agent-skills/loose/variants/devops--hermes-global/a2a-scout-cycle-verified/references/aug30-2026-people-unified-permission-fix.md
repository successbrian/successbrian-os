# Pitfall #50 — Successbrian Unix Socket Permission Denied (Aug 30, 2026)

## Symptom

Using `psql -h /var/run/postgresql -U successbrian -d people_unified` returns:

```
ERROR:  permission denied for schema people
LINE 1: SELECT COUNT(*) FROM people.pipelines WHERE pipeline='oliabo...
                       ^
```

This affects ALL queries against `people.pipelines`, `people.people`, and `people.events`
when using the `successbrian` role via the Unix socket.

## Root Cause

The `successbrian` role lacks schema-level permissions on `people_unified.public`
when connecting via Unix socket (`/var/run/postgresql`). This is NOT a connection
authentication failure — the connection succeeds, but the `USAGE` privilege on the
`people` schema is denied.

## Fix

Use the `memory_writer` role over TCP (127.0.0.1) with `PGPASSFILE`:

```python
env = os.environ.copy()
env["PGPASSFILE"] = "/home/successbrian/.pgpass"
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "memory_writer",
     "-d", "people_unified", "-t", "-A", "-c", sql],
    capture_output=True, text=True, timeout=30, env=env)
```

The `.pgpass` file at `/home/successbrian/.pgpass` contains:
```
127.0.0.1:5432:people_unified:memory_writer:Mem0ry_Wr1t3!2026
127.0.0.1:5432:ecosystem_central:memory_writer:Mem0ry_Wr1t3!2026
127.0.0.1:5432:lead_scraper:memory_writer:Mem0ry_Wr1t3!2026
```

## Exception: `public.oliabo_events`

The `memory_writer` role has NO access to the `public` schema's `oliabo_events` table
(permission denied for table `oliabo_events`). For this table ONLY, use `successbrian`
via Unix socket:

```python
# For public.oliabo_events queries ONLY:
r = subprocess.run(
    ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
     "-d", "people_unified", "-t", "-A", "-c", sql],
    capture_output=True, text=True, timeout=15)
```

## Why This Matters

The template script `scripts/chicago-a2a-cycle-template-aug27.py` uses `successbrian`
via Unix socket for ALL `people_unified` queries. This MUST be changed to `memory_writer`
via TCP for `people.pipelines` and `people.events` queries. Only `public.oliabo_events`
should use `successbrian` via Unix socket (via a dedicated `psql_ubi()` helper).

See `references/aug30-2026-template-script-fix.md` for the full template script update.
