# PgBouncer Enforcement — Sep 12 2026

## Problem
PgBouncer running on port 6432 (pool_size=20/user, max_db_connections=100) but bypassed by most applications connecting directly to port 5432. This negated all connection limits and caused load spikes from stuck EXPLAIN ANALYZE queries (16+ hour runtime).

## Root Causes Found
- `msv_scraper_firefox.py`: DB_DSN hardcoded as `host=127.0.0.1` (default port 5432)
- `msv_worker.py`: used `psql -h /var/run/postgresql` (Unix socket → port 5432)
- `people_discovery_swarm.py`: hardcoded `port: 5432`
- `successbrian-svc`: hardcoded `port=5432`
- `aggregator.py`: hardcoded `host: localhost` (defaults to 5432)
- Systemd services for gateways: PGPORT not set, defaulting to 5432
- Config drift: kilo-auto/free kept reappearing after service restarts

## Fix Pattern Applied
1. Update all DB_DSN strings: `port=5432` → `port=6432`
2. Update systemd service Environment: add `PGPORT=6432 PGHOST=127.0.0.1`
3. Clear Python `__pycache__` after code edits (stale .pyc reuse)
4. Restart services via systemd to pick up new PGPORT
5. Kill stale processes (pkill -9 -f) before restart
6. For msv_worker.py: replace psql command args with explicit `-p 6432`
7. For successbrian-svc: replace hardcoded port=5432 with port=6432

## Affected Files
- `/home/people_enricher/scrapers/msv/msv_scraper_v3.py`
- `/home/people_enricher/scrapers/msv/msv_scraper_firefox.py`
- `/home/people_enricher/scrapers/msv/verified_msv_scraper.py`
- `/home/people_enricher/workers/msv_worker.py`
- `/home/people_enricher/workers/people_discovery_swarm.py`
- `/home/people_enricher/scrapers/aggregator.py`
- `/home/successbrian/.local/bin/successbrian-svc`
- All systemd service files for: msv-scraper@, msv-worker@, verified-msv-scraper@, msv-firefox@, enrichment-worker, people-enricher

## Verification Commands
```bash
# Check PgBouncer clients (should be 40+)
psql -h 127.0.0.1 -p 6432 -U successbrian -d pgbouncer -c "SHOW CLIENTS"

# Check PgBouncer servers
psql -h 127.0.0.1 -p 6432 -U successbrian -d pgbouncer -c "SHOW SERVERS"

# Check direct connections (should be near zero or only PIDs matching PgBouncer server pool)
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "SELECT count(*) FROM pg_stat_activity WHERE client_port != 6432 AND pid <> pg_backend_pid()"

# Config violations check
for p in enrichment-people oliabo-drjerry-zoom oliabo-followup vera altair; do
    V=$(grep -c 'kilo-auto/free\|ollama' /home/successbrian/.hermes/profiles/$p/config.yaml)
    echo "$p: $V violations"
done
```

## Key Insight
On Sep 12 2026, PgBouncer showed 38 servers active while `pg_stat_activity` showed 60 "direct" connections — but these were ALL PgBouncer server-side connections, not bypassed clients. The PgBouncer server pool (PostgreSQL backend connections) always shows as direct connections on port 5432 from PostgreSQL's perspective. The correct verification is checking `SHOW CLIENTS` on port 6432 vs actual application process count, not `pg_stat_activity` client_port.
