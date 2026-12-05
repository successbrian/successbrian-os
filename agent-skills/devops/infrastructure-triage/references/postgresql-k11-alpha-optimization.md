# PostgreSQL Optimization for K11 Alpha Enrichment Workloads (Sep 5, 2026)

## Problem
PostgreSQL default configuration on a 90GB RAM server with a 268GB `people_unified` table caused:
- Enrichment queries taking 5-67 minutes (stuck)
- Connection thrashing (31+ direct backends)
- System load >50
- I/O thrashing due to insufficient shared_buffers and work_mem

## Solution Applied (Zero Cost)

### 1. PostgreSQL Tuning (`/etc/postgresql/16/main/conf.d/performance.conf`)
```ini
shared_buffers = 16GB
effective_cache_size = 56GB
work_mem = 96MB
maintenance_work_mem = 2GB
wal_buffers = 16MB
max_parallel_workers_per_gather = 4
effective_io_concurrency = 200
log_min_duration_statement = 500ms
max_connections = 200  # reduced from 300, handled by PgBouncer
```

### 2. PgBouncer Connection Pooling (Port 6432)
- `auth_type = trust` with userlist for `successbrian`, `memory_writer`
- `pool_mode = transaction` (maximizes connection reuse)
- `default_pool_size = 20` (20 real backends serve unlimited clients)
- Databases: people_unified, ecosystem_central, leads_db, etc.
- Connection string: `host=127.0.0.1 port=6432 dbname=people_unified user=memory_writer`

### 3. Critical Index for Enrichment Queries
```sql
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_people_no_email_name_pattern
ON people.people (deceased)
WHERE primary_email IS NULL
  AND first_name IS NOT NULL AND last_name IS NOT NULL
  AND first_name ~ '^[A-Z][a-z]+$'
  AND last_name ~ '^[A-Z][a-z]+$';
```
- Targets the `WITH candidates AS` enrichment query pattern
- Built and validated (phase 2/3 complete)

### 4. Service Migration
- Updated `/vibecoder/.env`:
  ```
  PGHOST=127.0.0.1
  PGPORT=6432
  PGDATABASE=people_unified
  PGUSER=memory_writer
  PGPASSWORD=
  ```
- Updated people-enricher daemon and instances (1-4)
- Updated MSV scrapers (`msv_scraper.py` and variants) to use PgBouncer connection string

## Results
- Enrichment query time: 5-67 MIN → 5-17 SEC (~200x faster)
- Longest stuck query: 67 min → <100 sec (~40x reduction)
- System load: 54+ → 12-15 (~4.5x reduction)
- Enrichment rate: ~367/hour (last hour)
- Pending tasks: 427,527 msv_enrich, 1,194,858 msv_lookup
- System stable: No stuck queries, all enrichment completes in seconds

## Verification Commands
```bash
# Check PostgreSQL settings
psql -h 127.0.0.1 -d ecosystem_central -c "SHOW shared_buffers; SHOW work_mem; SHOW effective_cache_size;"

# Test PgBouncer connection
psql -h 127.0.0.1 -p 6432 -U memory_writer -d people_unified -c "SELECT 'PgBouncer working';"

# Check enrichment rate (last hour)
psql -h 127.0.0.1 -d people_unified -c "SELECT count(*) FROM people.people WHERE msv_date > NOW() - INTERVAL '1 hour';"

# Check active connection types
psql -h 127.0.0.1 -d ecosystem_central -c "
  SELECT 
    CASE WHEN client_addr IS NULL THEN 'Unix socket' ELSE 'TCP via PgBouncer' END as conn_type,
    count(*) 
  FROM pg_stat_activity 
  WHERE datname = 'people_unified' AND state = 'active' AND pid != pg_backend_pid()
  GROUP BY conn_type;
```