# PostgreSQL + PgBouncer Tuning for High-Load DB (K11 Alpha — Sep 4, 2026)

## Context
- **Server:** K11-ALPHA (90GB RAM, 1.8TB NVMe)
- **DB:** PostgreSQL 16.15
- **Problem:** 268GB `people_unified` DB with 31 concurrent stuck enrichment queries (5-67 min each)
- **Root cause:** Default PostgreSQL config for small VM applied to 90GB RAM server

## Symptoms Before Fix
| Metric | Value | Problem |
|--------|-------|---------|
| `shared_buffers` | 128MB | 0.14% of RAM — 71GB hot table never cached |
| `effective_cache_size` | 4GB | Planner assumes tiny cache, picks bad plans |
| `work_mem` | 4MB | Every sort/hash spills to disk |
| `maintenance_work_mem` | 64MB | Index builds/vacuum crawl |
| Connections | 31 direct backends | No pooling, each query = 1 backend process |
| Stuck queries | 5-67 min | Full table scans on 71GB `people.people` |

## Applied Fix (Tier 1 — 0$, ~5 min downtime)

### PostgreSQL Config (`/etc/postgresql/16/main/conf.d/performance.conf`)
```ini
# Memory
shared_buffers = 16GB          # 18% of 90GB RAM
effective_cache_size = 56GB    # 64% of RAM — planner sees 71GB table fits
work_mem = 96MB                # Sorts/hashes in memory
maintenance_work_mem = 2GB     # Fast index builds/vacuum
temp_buffers = 64MB            # Temp tables

# WAL
wal_buffers = 16MB             # Larger WAL buffers

# Parallelism
max_worker_processes = 16
max_parallel_workers_per_gather = 4
max_parallel_workers = 8
max_parallel_maintenance_workers = 2

# Checkpoint/IO
checkpoint_completion_target = 0.95
max_wal_size = 4GB
min_wal_size = 1GB
effective_io_concurrency = 200
maintenance_io_concurrency = 20

# Logging (slow query visibility)
log_min_duration_statement = 500
log_line_prefix = '%t [%p] %u@%d '
log_checkpoints = on
```

### PgBouncer Config (`/etc/pgbouncer/pgbouncer.ini`)
```ini
[databases]
ecosystem_central = host=127.0.0.1 port=5432 dbname=ecosystem_central
people_unified = host=127.0.0.1 port=5432 dbname=people_unified
lead_scraper = host=127.0.0.1 port=5432 dbname=lead_scraper
intel_hub_prod = host=127.0.0.1 port=5432 dbname=intel_hub_prod
llm_trainer = host=127.0.0.1 port=5432 dbname=llm_trainer
altair = host=127.0.0.1 port=5432 dbname=altair
anythingllm = host=127.0.0.1 port=5432 dbname=anythingllm
oliabo_db = host=127.0.0.1 port=5432 dbname=oliabo_db
leads_db = host=127.0.0.1 port=5432 dbname=leads_db

[pgbouncer]
listen_addr = 127.0.0.1
listen_port = 6432
auth_type = trust
auth_user = successbrian
admin_users = successbrian

# Transaction pooling (key for connection reduction)
pool_mode = transaction
default_pool_size = 20
reserve_pool_size = 5
max_client_conn = 200
max_db_connections = 100

server_reset_query = DISCARD ALL
server_check_delay = 5
server_lifetime = 3600
server_idle_timeout = 600
```

## Result (Immediate)
| Metric | Before | After |
|--------|--------|-------|
| Stuck query time | 5-67 min | 5-17 sec |
| Active backends (people_unified) | 31 | 19 (15 via pool) |
| Query latency (candidates query) | Full scan | 5.6ms for LIMIT 100 |
| Connection overhead | 1 backend/query | Pooled transaction |

## Critical Index Build (Tier 2 — 0$)
```sql
-- Partial index for the exact enrichment query pattern
CREATE INDEX CONCURRENTLY idx_people_no_email_name_pattern
ON people.people (deceased)
WHERE primary_email IS NULL
  AND first_name IS NOT NULL
  AND last_name IS NOT NULL
  AND first_name ~ '^[A-Z][a-z]+$'
  AND last_name ~ '^[A-Z][a-z]+$';
```
- Phase 1: table scan (minutes on 71GB)
- Phase 2: "waiting for writers" (CONCURRENTLY waits for open transactions)
- No blocking reads/writes

## Next Tier ($250 — This Week)
**4TB NVMe dedicated for PG data + WAL**
- Current: 1.8TB NVMe shared with root FS
- Target: Separate NVMe for `/var/lib/postgresql/16/main` + WAL
- Isolates 268GB `people_unified` I/O from OS / other services

## Migration Script (When 4TB NVMe Arrives)
```bash
# 1. Stop PG
sudo systemctl stop postgresql@16-main

# 2. Mount new NVMe at /mnt/pgdata
# 3. Copy data dir (rsync -aHAX /var/lib/postgresql/16/main/ /mnt/pgdata/)

# 4. Update postgresql.conf: data_directory = '/mnt/pgdata/16/main'

# 5. Update PG version 16 service override
sudo systemctl edit postgresql@16-main
# [Service]
# Environment=PGDATA=/mnt/pgdata/16/main

# 6. Start
sudo systemctl start postgresql@16-main

# 6. Create tablespace for people_unified on new disk
psql -c "CREATE TABLESPACE pg_fast LOCATION '/mnt/pgdata/tablespaces/pg_fast';"
psql -c "ALTER DATABASE people_unified SET TABLESPACE pg_fast;"
```

## Verification Commands
```bash
# Check active settings
psql -c "SELECT name, setting, unit FROM pg_settings 
WHERE name IN ('shared_buffers','work_mem','effective_cache_size',
'maintenance_work_mem','max_worker_processes','max_parallel_workers_per_gather');"

# Monitor index build
psql -d people_unified -c "
SELECT pid, phase, tuples_done, tuples_total 
FROM pg_stat_progress_create_index 
WHERE relid = 'people.people'::regclass;"

# Check PgBouncer pools
psql -h 127.0.0.1 -p 6432 -U successbrian -d ecosystem_central -c "SHOW pools;"

# Connection comparison
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central -c "SELECT count(*) FROM pg_stat_activity;"
psql -h 127.0.0.1 -p 6432 -U successbrian -d ecosystem_central -c "SELECT count(*) FROM pg_stat_activity;"
```

## Connection String Update for All Scripts
```
# Before (direct PG)
postgresql://successbrian@127.0.0.1:5432/ecosystem_central
postgresql://successbrian@127.0.0.1:5432/people_unified

# After (via PgBouncer — port 6432)
postgresql://successbrian@127.0.0.1:6432/ecosystem_central
postgresql://successbrian@127.0.0.1:6432/people_unified
```

All existing queries work unchanged — PgBouncer passes them through in transaction mode.

## Key Lessons
1. **Default PG config is for 1-4GB RAM VMs.** On 90GB RAM, `shared_buffers=128MB` is a 99.8% waste of available memory.
2. **Connection pooling is not optional** when you have 30+ concurrent enrichment workers. PgBouncer transaction pooling reduced 31 direct backends to ~15 pooled.
3. **Partial indexes on filtered columns** beat full-table indexes for specific query patterns. The `idx_people_no_email_name_pattern` targets exactly the `WITH candidates AS` filter.
4. **`log_min_duration_statement = 500ms`** gives immediate visibility into slow queries without waiting for user complaints.
5. **The chaos was config, not hardware.** 693GB free on NVMe, 90GB RAM — the server was massively underutilized because PG was configured for a Raspberry Pi.