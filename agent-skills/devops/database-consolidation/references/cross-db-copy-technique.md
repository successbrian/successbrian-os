# Cross-Database COPY / Data Transfer

Technique for moving data between two PostgreSQL databases when cross-DB queries are impossible.

## The Block

PostgreSQL does not support cross-database queries. This query fails:
```sql
INSERT INTO people_unified.lead_scraper.obituary_raw (url, ...)
SELECT url, ... FROM ecosystem_central.lead_scraper.obituary_raw;
-- ERROR: cross-database references are not implemented
```

## The Fix: Export → Import

### ⚠️ /tmp Trap — Postgres Can't Write There

**Critical pitfall discovered Jun 15, 2026:** Despite what you'd expect, `sudo -u postgres psql -c "\COPY ... TO '/tmp/export.tsv'"` fails with:

```
/backup.tsv: Permission denied
```

The `postgres` system user cannot write to `/tmp` on this system. Use a postgres-accessible directory instead:

```bash
sudo ls /var/lib/postgresql/   # confirm exists
sudo -u postgres psql -d old_db -c "\
  \\COPY (SELECT ... FROM old_schema.table ORDER BY id)
  TO '/var/lib/postgresql/export.tsv' DELIMITER E'\\t' CSV;"
```

Then make the file readable before importing:

```bash
sudo chmod 644 /var/lib/postgresql/export.tsv
```

### Step 1: Server-side COPY (requires superuser — uses postgres-accessible path)

```bash
sudo -u postgres psql -d old_db -c "\
  \\COPY (SELECT id, url, source, raw_html, raw_text, fetched_at, processed, deceased_name
  FROM lead_scraper.obituary_raw ORDER BY id)
  TO '/var/lib/postgresql/export.tsv' DELIMITER E'\\t' CSV;"
```

### Step 2: Client-side \\COPY (any user)

```bash
psql -h /var/run/postgresql -U successbrian -d new_db -c "\
  \\COPY new_schema.table (col1, col2, ...)
  FROM '/var/lib/postgresql/export.tsv' DELIMITER E'\\t' CSV;"
```

### Why Two Steps

| Method | Requires | Works For |
|--------|----------|-----------|
| Server `COPY` | `pg_read_server_files` role | Postgres superuser only |
| Client `\\copy` | Read access to local file | Any user |

Files at `/var/lib/postgresql/` written by `sudo -u postgres` are group-readable (`rw-rw-r--`), so `successbrian` can read them back via `\\copy`.

## Alternative: Pipe Through STDIN

Best option when filesystem permissions are an issue or you want no temp files:

```bash
sudo -u postgres psql -d old_db -t -A -F $'\\t' -c "SELECT ..." | \
  psql -h /var/run/postgresql -U successbrian -d new_db -c "COPY new_schema.table (col1, col2, ...) FROM STDIN DELIMITER E'\\t' CSV;"
```

This pattern:
- Avoids filesystem write permissions entirely
- Works in one pipeline (no intermediate file)
- Both sides use `-c` (command mode), not `\copy` (meta-command)

**Tradeoff:** Harder to debug if the pipe breaks — you see only the final error, not the intermediate data. For large datasets (>100K rows), pre-export to file is more reliable.

## Results (Jun 15, 2026)

129,541 obituary records transferred from `ecosystem_central` → `people_unified` in ~60s total.
