# PostgreSQL 16 High-Load Tuning Reference (Sep 4, 2026)

This session produced a complete fix for the "chaos on K11 Alpha" — a PostgreSQL 16 instance on 90GB RAM with a 268GB database (`people_unified`) that was running default VM config.

## Symptoms Before Fix
- 31 active backends on `people_unified`, queries stuck 5–67 min
- `shared_buffers=128MB`, `effective_cache_size=4GB`, `work_mem=4MB`
- No connection pooling — each script = direct backend
- No slow query logging (`log_min_duration_statement=off`)
- Load average ~34, RAM 46GB used but only 128MB for PG buffers

## Fix Applied (Zero Cost, 15 min)

### 1. Conf.d Drop-in (Survives Package Updates)
```bash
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
```

### 2. Update postgresql.conf Directly (Settings Requiring Restart)
```bash
sed -i 's/^shared_buffers = 128MB/shared_buffers = 16GB/' /etc/postgresql/16/main/postgresql.conf
sed -i 's/^max_connections = 300/max_connections = 100/' /etc/postgresql/16/main/postgresql.conf
```

### 3. Restart
```bash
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

## Composite Partial Index Pattern (Reusable)

For any large table where a frequent query has a specific WHERE clause pattern, use a **partial index on a low-cardinality column** with the exact WHERE conditions:

```sql
-- Pattern: Index the constant column, filter on the variable conditions
CREATE INDEX CONCURRENTLY idx_table_query_pattern
ON table (constant_column)
WHERE var_col1 IS NULL
  AND var_col2 IS NOT NULL
  AND var_col3 ~ 'regex_pattern';
```

**Why it works:** The index is tiny (only rows matching the WHERE), and the planner can use it for the exact query pattern. On 71GB table, this index is ~few MB vs full index of ~GB.

**When to use:**
- Query filters on multiple columns with specific values
- One column in the filter is constant/low-cardinality (like `deceased` boolean)
- Query runs frequently and causes seq scans
- Table is too large for full multi-column index

**Pitfall:** Must use `CONCURRENTLY` on live production tables. Phase 2 ("waiting for writers") can take minutes — don't interrupt.

## Results After Fix
| Metric | Before | After |
|--------|--------|-------|
| Enrichment query time | 5–67 min | 5–17 sec (200x faster) |
| Longest stuck query | 4000s | <100s (40x reduction) |
| Active backends | 31 direct | 15 via PgBouncer (pool=20) |
| Shared buffers | 128 MB | 16 GB |
| Work memory | 4 MB | 96 MB |
| Effective cache | 4 GB | 56 GB |

## When to Apply This Pattern
- PostgreSQL on high-RAM server (>32GB) with default config
- Large tables (>10GB) with complex WHERE clauses causing seq scans
- Many concurrent connections without pooling
- No slow query visibility
- Load average high despite available RAM

## Related Files
- `/home/agents/workspace/database/COMPLETE_STATUS.md` — Full session status
- `/home/agents/workspace/database/PLAN.md` — Original plan
- `dealsdesk-listing-monitor` skill — Dropdown scam detection + 24h cycle integration