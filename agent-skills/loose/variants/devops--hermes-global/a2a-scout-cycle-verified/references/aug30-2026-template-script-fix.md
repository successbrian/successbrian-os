# Template Script Fix — Aug 30, 2026

## Problem

The `scripts/chicago-a2a-cycle-template-aug27.py` template uses a `psql()` function that queries
`people_unified` via `successbrian` over the **Unix socket** (`-h /var/run/postgresql -U successbrian`):

```python
def psql(db, query, timeout=30):
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
         "-d", db, "-t", "-A", "-c", query], ...)
```

**This fails with `ERROR: permission denied for schema people`** on all `people.pipelines`,
`people.people`, and `people.events` queries. The `successbrian` role lacks schema permissions
via Unix socket (but works for `public.oliabo_events`).

## Fix (Applied to the corrected template script: scripts/chicago-a2a-cycle-aug30.py)

The old `scripts/chicago-a2a-cycle-template-aug27.py` was NOT updated — it still
uses the broken `psql()` function with `successbrian`. The corrected, verified
version is `scripts/chicago-a2a-cycle-aug30.py` which uses `pg_people()` and
`pg_oliabo_events()` as described below.

### 1. `psql()` — use `memory_writer` over TCP (127.0.0.1) with `PGPASSFILE`

```python
def psql(db, query, timeout=30):
    """Query people_unified via memory_writer over TCP (127.0.0.1) + PGPASSFILE.
    FIX (Aug 30): successbrian via Unix socket returns 'permission denied for schema people'.
    For public.oliabo_events, use psql_ubi() instead."""
    env = os.environ.copy()
    env["PGPASSFILE"] = "/home/successbrian/.pgpass"
    try:
        r = subprocess.run(
            ["psql", "-h", "127.0.0.1", "-U", "memory_writer",
             "-d", db, "-t", "-A", "-c", query],
            capture_output=True, text=True, timeout=timeout, env=env)
        return r.stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"
```

### 2. Add `psql_ubi()` — for `public.oliabo_events` (requires `successbrian` via Unix socket)

`memory_writer` has **no access** to `public.oliabo_events` (permission denied for table).
Use `successbrian` via Unix socket for this one table only:

```python
def psql_ubi(query, timeout=15):
    """Query public.oliabo_events via successbrian over Unix socket."""
    try:
        r = subprocess.run(
            ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
             "-d", "people_unified", "-t", "-A", "-c", query],
            capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"
```

### 3. Change `dream_big` query to use `psql_ubi()` instead of `psql("people_unified", ...)`

```python
# Before (BROKEN — permission denied for table oliabo_events):
dream_big = psql("people_unified",
    "SELECT name, event_date, metro, registrations, status FROM public.oliabo_events ...")

# After (FIXED — uses successbrian via Unix socket):
dream_big = psql_ubi(
    "SELECT name, event_date, metro, registrations, status FROM public.oliabo_events ...")
```

All other `people.events` and `people.pipelines` queries continue using `psql()` (now with `memory_writer`).

### 4. `psql_agent_reports()` — already correct (uses `memory_writer` via TCP)

No change needed. Already uses `memory_writer` + TCP + PGPASSFILE for `ecosystem_central.lead_scraper.agent_reports`.

## Connection Summary

| Table | Database | Role | Transport | Notes |
|-------|----------|------|-----------|-------|
| `people.pipelines` | people_unified | memory_writer | TCP (127.0.0.1) | Main pipeline queries |
| `people.events` | people_unified | memory_writer | TCP (127.0.0.1) | Event queries (Aug 15, Chicago) |
| `public.oliabo_events` | people_unified | successbrian | Unix socket | Registration tracking — memory_writer denied |
| `lead_scraper.agent_reports` | ecosystem_central | memory_writer | TCP (127.0.0.1) | Report INSERT — successbrian denied |

## PGPASSFILE

```
/home/successbrian/.pgpass contains:
127.0.0.1:5432:people_unified:memory_writer:Mem0ry_Wr1t3!2026
127.0.0.1:5432:ecosystem_central:memory_writer:Mem0ry_Wr1t3!2026
127.0.0.1:5432:lead_scraper:memory_writer:Mem0ry_Wr1t3!2026
```

The `env["PGPASSFILE"]` must be set in the subprocess environment when using `memory_writer`.

## Verified

Aug 30, 2026 08:35 UTC cycle (11th hijack recurrence) — all queries executed
successfully with `memory_writer` via TCP. `public.oliabo_events` query returned
`Dream Big Fresno|2026-08-15|fresno|0|announced` via `successbrian` Unix socket.
`people.pipelines` state breakdown returned `CA|871602` in <1s. `people.events`
query returned both Aug 15 events (Dream Big Fresno + Atlanta competitor) in <1s.
Post-cycle agent status verified: host=alpha, role=scout, status=active (reclaim_held=true).
