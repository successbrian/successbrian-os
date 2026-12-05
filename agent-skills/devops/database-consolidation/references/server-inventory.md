# Full PostgreSQL Server Inventory

Technique for listing every database, every schema, every table, and their sizes on a PostgreSQL server — done in two queries, no looping.

## The Pattern

### Step 1: All Databases with Sizes

```sql
SELECT datname, pg_size_pretty(pg_database_size(datname)) as size
FROM pg_database
WHERE datistemplate = false
ORDER BY pg_database_size(datname) DESC;
```

**Note:** `pg_database_size()` can be slow on databases with heavy write load. For a quick estimate, omit the size column and add sizes via `\l+` in psql.

### Step 2: All Tables Across All Non-Template Databases

```bash
# For each database, list schemas and tables
for db in $(psql -h /var/run/postgresql -U user -t -A -c "SELECT datname FROM pg_database WHERE datistemplate = false ORDER BY 1"); do
    echo "=== $db ==="
    psql -h /var/run/postgresql -U user -d "$db" -t -A -c "
        SELECT schemaname, tablename
        FROM pg_tables
        WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
        ORDER BY schemaname, tablename;" 2>/dev/null || echo "  (no access)"
done
```

### Step 3: Group by Schema for Readable Output

Use Python to group tables by schema:

```python
dbs = ['db1', 'db2', ...]  # from step 1
for db in dbs:
    r = terminal(f"... -d {db} -c \"SELECT schemaname, tablename FROM pg_tables WHERE ...\"")
    tables = r.get('output','').strip()
    if not tables: continue
    schemas = {}
    for line in tables.split('\n'):
        if '|' in line:
            s, t = line.split('|', 1)
            schemas.setdefault(s, []).append(t)
    for s, tbls in schemas.items():
        print(f"  {s}: {', '.join(tbls[:8])} (+{len(tbls)-8} more)" if len(tbls)>8 else f"  {s}: {', '.join(tbls)}")
```

### Access Pitfalls

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| `ERROR: permission denied for schema infrastructure` | User has no USAGE on that schema | `sudo -u postgres psql -d db -c "GRANT USAGE ON SCHEMA schema TO user;"` |
| `(no access)` | User can't CONNECT to the database | Check `pg_hba.conf` or grant CONNECT privilege |
| `TIMEOUT` on `pg_stat_user_tables` | Table too large, query plan too expensive | Use `reltuples` estimate instead: `SELECT reltuples::bigint FROM pg_class WHERE relname='table'` |
| `ERROR: cross-database references are not implemented` | Tried `SELECT ... FROM other_db.schema.table` | Use export/import pattern (see cross-db-copy-technique.md) |

### Results (Jun 15, 2026 Production Server)

```
14 databases across 1 server:
  people_unified        34 tables (main — people, emails, phones, pipeline, lead_scraper staging)
  leads_db              90 tables (legacy Gamma — gamma_data, mlm, outreach, sbos)
  anythingllm           32 tables (vector DB)
  sb_os                 31 tables (system)
  intel_hub_prod        19 tables (Alpha intel — cross_forum, influencer_vault)
  lead_scraper          15 tables (Gamma-era — chamber_members, enriched_leads)
  ecosystem_central      2 tables (retired — only infrastructure nodes remain)
  business_intelligence  7 tables
  goal_system            7 tables
  event_intel            6 tables
  contact_management     1 table
  oliabo_gotbackup       3 tables
  cryptostreemz          0 (no access)
  email_analytics        0 (no access)
```
