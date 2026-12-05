# PSQL Connection in Cron Mode — Password with `!` Character Workaround

## The Problem

The `memory_writer` database password `Mem0ry_Wr1t3!2026` contains `!` which triggers bash history expansion. This causes intermittent `password authentication failed` errors when:
- Using `export PGPASSWORD=...` in shell (the `!` gets consumed by history expansion)
- Using `set +H; PGPASSWORD='...' psql ... -c "SELECT ..."` with SQL containing single quotes
- Using `os.environ['PGPASSWORD']` in Python subprocess (the `!` may be consumed differently by the subprocess)

## The Workaround: `-f` Flag with SQL File

**Confirmed working (Jul 10, 2026):** Write the SQL to a temp file, then use `psql -f file.sql`:

```bash
# 1. Write SQL to a file (via write_file tool or Python)
cat > /tmp/query.sql << 'SQLEOF'
INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary)
VALUES ('oliabo-atlanta', 'search_cycle', 'Cycle completed: 0 new leads');
SQLEOF

# 2. Run psql with -f flag
set +H; PGPASSWORD='Mem0ry_Wr1t3!2026' psql -h 127.0.0.1 -p 5432 \
  -U memory_writer -d ecosystem_central -f /tmp/query.sql
```

**Why it works:** The `-f` flag reads SQL from a file, bypassing the shell's `-c` string parsing entirely. The `!` in PGPASSWORD is handled by `set +H` (disable history expansion) and the file-based SQL avoids inline quote conflicts.

### Hybrid: Use `write_file` Tool + `terminal` Tool

```python
# In Python (psycopg2 also fails with this password)
# Instead:
# Step 1: write_file("/tmp/report.sql", "INSERT INTO ...")
# Step 2: terminal("set +H; PGPASSWORD='***' psql -h 127.0.0.1 ... -f /tmp/report.sql")
```

### Failing Approaches (do NOT use)

```bash
# ❌ Env var in subshell — ! gets consumed even in single-quoted string
PGPASSWORD='Mem0ry_Wr1t3!2026' psql -h 127.0.0.1 -U memory_writer \
  -d ecosystem_central -c "SELECT COUNT(*) FROM leads;"

# ❌ Python subprocess with os.environ — also fails
env = os.environ.copy()
env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
subprocess.run(['psql', ...], env=env)  # intermittent auth failure

# ❌ psycopg2 with TCP connection — fails (same `!` issue or pg_hba.conf rejection)
conn = psycopg2.connect(host="127.0.0.1", user="memory_writer",
                        password="Mem0ry_Wr1t3!2026", dbname="ecosystem_central")
```

## Universal Socket Connection (No Password)

The `successbrian` user via Unix socket does NOT need a password:

```bash
psql -h /var/run/postgresql -U successbrian -d people_unified -c "SELECT 1;"
```

This works for `people_unified` queries. Only `ecosystem_central` requires the `memory_writer` TCP user.

## Cron Mode Quirk

In cron mode, `execute_code()` is blocked entirely. You must use:
- The `terminal` tool with `set +H; PGPASSWORD='...' psql -f /tmp/file.sql` pattern
- OR the `write_file` tool to create SQL files + `terminal` to run them
- Do NOT use `python3 << 'EOF'` heredocs — these are blocked by the Tirith security scanner in cron mode

### Proven Cron-Mode Script Pattern

```bash
# 1. Write SQL to file (via the write_file tool)
# write_file("/tmp/atlanta_report.sql", "INSERT INTO lead_scraper.agent_reports...")

# 2. Execute in terminal
set +H; PGPASSWORD='Mem0ry_Wr1t3!2026' psql -h 127.0.0.1 -p 5432 \
  -U memory_writer -d ecosystem_central -f /tmp/atlanta_report.sql
```

This was verified working on Jul 10, 2026 — the `INSERT 0 1` confirmation was returned successfully after multiple prior failures with other connection methods.
