# Cross-Database Table Discovery Pattern

**When**: Need to locate tables across multiple PostgreSQL databases in the ecosystem (e.g. `production_hourly`, `pipeline_throughput`) without knowing which database holds them.

**Problem**: A task may name tables without stating which database contains them. Connecting to the wrong DB or guessing by table name is error-prone and slow.

**Solution**: Iterate over the known candidate databases, query each for the target table(s) using `information_schema.tables`, and use the first match as the target.

**Commands (shell/script)**:

```bash
# Discover DB for tables ['t1','t2']
for db in leads_db people_unified lead_scraper ecosystem_central business_intelligence; do
  echo "=== $db ==="
  psql -h /var/run/postgresql -U successbrian -d "$db" -t -c \
    "SELECT table_name FROM information_schema.tables
     WHERE table_schema = 'public' AND table_name IN ('t1','t2');" 2>&1
  if [ $? -eq 0 ] && psql -h /var/run/postgresql -U successbrian -d "$db" -t -c "SELECT 1 LIMIT 1" 2>&1 | grep -q "1 row"; then
    echo "FOUND in $db"
    break
  fi
done
```

**Usage in cron or background jobs**:

```python
import subprocess, os

candidate_dbs = ['leads_db', 'people_unified', 'lead_scraper', 'ecosystem_central', 'business_intelligence']
target_tables = ['production_hourly', 'pipeline_throughput']

for db in candidate_dbs:
    for tbl in target_tables:
        cmd = [
            'psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
            '-d', db, '-t', '-c',
            f"SELECT 1 FROM information_schema.tables
             WHERE table_schema = 'public' AND table_name = '{tbl}'"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.stdout.strip() == '1':
            print(f"Table '{tbl}' found in '{db}'. Use this DB for subsequent queries.")
            # Proceed with psycopg2 using this DB
            break
    else:
        continue
    break
else:
    print("ERROR: Target table(s) not found in any candidate database.")
    # Fall back to altair or raise
```

**Notes**:
- Works in any environment where you have peer auth (`successbrian`) or SSH key.
- Use `psycopg2.connect(..., dbname=db, ...)` once the DB is identified for subsequent writes/queries.
- Keep the candidate list in sync with ecosystem growth; it's safe to query non‑existent DBs.
- For high‑volume automation (e.g. 30+ tables), group the tables per DB to reduce roundtrips.