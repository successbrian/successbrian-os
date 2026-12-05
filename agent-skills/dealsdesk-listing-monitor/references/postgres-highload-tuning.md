# PostgreSQL High-Load Tuning Reference (Sep 4, 2026)

This session produced a complete fix for the "chaos on K11 Alpha" — a PostgreSQL 16 instance on 90GB RAM with a 268GB database (`people_unified`) that was running default VM config.

## Symptoms Before Fix
- 31 active backends on `people_unified`, queries stuck 5–67 min
- `shared_buffers=128MB`, `effective_cache_size=4GB`, `work_mem=4MB`
- No connection pooling — each script = direct backend
- No slow query logging (`log_min_duration_statement=off`)
- Load average ~34, RAM 46GB used but only 128MB for PG buffers

## Fix Applied (Zero Cost, 15 min)
```bash
# 1. Conf.d drop-in (survives package updates)
cat > /etc/postgresql/16/main/conf.d/performance.conf <<'EOF'
shared_buffers = 16GB
effective_cache_size = 56GB
work_mem = 96MB
maintenance_work_mem = 2GB
wal_buffers = 16MB
max_worker_processes = 16
max_parallel_workers_per_gather = 4
effective_io_concurrency = 200
checkpoint_completion_target = 0.95
log_min_duration_statement = 500
EOF

# 2. Also update postgresql.conf directly for settings requiring restart
sed -i 's/^shared_buffers = 128MB/shared_buffers = 16GB/' /etc/postgresql/16/main/postgresql.conf
sed -i 's/^max_connections = 300/max_connections = 100/' /etc/postgresql/16/main/postgresql.conf

# 3. Restart
systemctl restart postgresql@16-main
```

## PgBouncer Install (Zero Cost, 5 min)
```bash
apt-get install -y pgbouncer

# /etc/pgbouncer/pgbouncer.ini
[databases]
ecosystem_central = host=127.0.0.1 port=5432 dbname=ecosystem_central
people_unified = host=127.0.0.1 port=5432 dbname=people_unified
lead_scraper = host=127.0.0.1 port=5432 dbname=lead_scraper
# ... other databases ...

[pgbouncer]
listen_addr = 127.0.0.1
listen_port = 6432
auth_type = trust
auth_user = successbrian
admin_users = successbrian
pool_mode = transaction
default_pool_size = 20
max_client_conn = 200
max_db_connections = 100
server_reset_query = DISCARD ALL
server_idle_timeout = 600

systemctl enable --now pgbouncer
```

## Composite Partial Index (For Enrichment Queries)
```sql
-- Targets: WITH candidates AS (SELECT ... FROM people.people WHERE primary_email IS NULL ...)
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_people_no_email_name_pattern
ON people.people (deceased)
WHERE primary_email IS NULL
  AND first_name IS NOT NULL
  AND last_name IS NOT NULL
  AND first_name ~ '^[A-Z][a-z]+$'
  AND last_name ~ '^[A-Z][a-z]+$';
```
- Builds in ~10 min on 71GB table (CONCURRENTLY = no blocking)
- Phase 2 ("waiting for writers before build") is normal for active tables

## Verification Commands
```bash
# Check active settings
psql -c "SELECT name, setting, unit FROM pg_settings WHERE name IN ('shared_buffers','work_mem','effective_cache_size','maintenance_work_mem','max_connections');"

# Test PgBouncer
psql -h 127.0.0.1 -p 6432 -U successbrian -d ecosystem_central -c "SELECT 1;"

# Monitor index build
psql -d people_unified -c "SELECT pid, phase, tuples_done, tuples_total FROM pg_stat_progress_create_index WHERE relid = 'people.people'::regclass;"

# Check active queries
psql -c "SELECT datname, count(*) FROM pg_stat_activity WHERE state='active' GROUP BY datname;"
```