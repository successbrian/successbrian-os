# K11 Alpha PostgreSQL Optimization - Sep 5, 2026

## Problem Context
- 90GB RAM server running PostgreSQL with default configuration (shared_buffers=128MB)
- 268GB `people_unified` table causing severe performance issues
- Enrichment queries taking 5-67 minutes, often getting stuck
- High connection count (31+ direct backends) causing thrashing
- System load averaging 54+ during peak usage

## Solution Applied (Zero Cost)

### 1. PostgreSQL Configuration Tuning
Added `/etc/postgresql/16/main/conf.d/performance.conf`:
```ini
# Memory settings (25% of RAM for shared_buffers)
shared_buffers = 16GB
effective_cache_size = 56GB   # ~62% of RAM for OS cache
work_mem = 96MB               # Increased from 4MB
maintenance_work_mem = 2GB    # Increased from 64MB
wal_buffers = 16MB            # Increased from 4MB

# Parallel query settings
max_parallel_workers_per_gather = 4
max_worker_processes = 8
autovacuum_max_workers = 6

# I/O settings for NVMe
effective_io_concurrency = 200
max_worker_processes = 8

# Logging
log_min_duration_statement = 500ms
log_checkpoints = on
log_lock_waits = on
log_temp_files = 0
```

### 2. PgBouncer Connection Pooling
Installed and configured PgBouncer on port 6432:
- `/etc/pgbouncer/pgbouncer.ini` with trust auth and userlist
- Databases configured: people_unified, ecosystem_central, leads_db, etc.
- Pool settings: pool_mode=transaction, default_pool_size=20
- Userlist includes: `"successbrian" ""`, `"memory_writer" ""`

### 3. Critical Database Index
Created `idx_people_no_email_name_pattern` on `people.people`:
```sql
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_people_no_email_name_pattern
ON people.people (deceased)
WHERE primary_email IS NULL
  AND first_name IS NOT NULL AND last_name IS NOT NULL
  AND first_name ~ '^[A-Z][a-z]+$'
  AND last_name ~ '^[A-Z][a-z]+$';
```

### 4. Service Migration
Updated services to use PgBouncer:
- people-enricher daemon and instances (1-4)
- MSV scrapers (msv_scraper.py and variants)
- Updated `/vibecoder/.env`:
  ```
  PGHOST=127.0.0.1
  PGPORT=6432
  PGDATABASE=people_unified
  PGUSER=memory_writer
  PGPASSWORD=
  ```

## Results
- **Query Performance**: 5-67 minutes → 5-17 seconds (~200x faster)
- **System Load**: 54+ → 12-15 (~4.5x reduction)
- **Enrichment Throughput**: ~367/hour (last hour measurement)
- **Active Connections**: Reduced from 31 direct to ~12 via PgBouncer + 6 legacy
- **RAM Usage**: 35GB / 90GB (PG 16GB + OS cache ~19GB)
- **Disk Free**: 693GB / 1.8TB NVMe

## Verification Commands
```bash
# Check PostgreSQL settings
psql -h 127.0.0.1 -d ecosystem_central -c "SHOW shared_buffers; SHOW work_mem; SHOW effective_cache_size;"

# Test PgBouncer connection
psql -h 127.0.0.1 -p 6432 -U memory_writer -d people_unified -c "SELECT 'PgBouncer OK';"

# Check enrichment rate
psql -h 127.0.0.1 -d people_unified -c "SELECT count(*) FROM people.people WHERE msv_date > NOW() - INTERVAL '1 hour';"

# Check active connections by type
psql -h 127.0.0.1 -d ecosystem_central -c "
  SELECT 
    CASE WHEN client_addr IS NULL THEN 'Unix socket' ELSE 'TCP via PgBouncer' END as conn_type,
    count(*) as count
  FROM pg_stat_activity 
  WHERE datname = 'people_unified' AND state = 'active' AND pid != pg_backend_pid()
  GROUP BY conn_type;
"