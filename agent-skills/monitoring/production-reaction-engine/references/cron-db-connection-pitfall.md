# Cron DB Connection Pitfall: PGPORT Override

## Problem
In cron context, `PGPORT=6432` is often set in the environment (PgBouncer). When PgBouncer is down or rejecting connections, `psql` fails on socket `/var/run/postgresql/.s.PGSQL.6432`.

## Symptoms
```
psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory
```

## Fix
Override `PGPORT=5432` for direct Postgres access:
```bash
PGPORT=5432 psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "..."
```

## When to apply
Any time running DB verification queries during the production gate and psql connection fails. Check `pg_isready -p 5432` first — port 5432 typically accepts connections directly even when PgBouncer is down.

## Related
- `scripts/production_gate_verify.sh` — consolidated 6-step gate script
- PgBouncer userlist may block `postgres` user (contains only `successbrian` and `memory_writer`) — use PGPORT=5432 bypass
