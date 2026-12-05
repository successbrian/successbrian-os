# psql in Cron Jobs — Shell Escaping Pattern

> Problem: `psql -c "SQL"` in cron/scheduled jobs fails silently or with cryptic bash syntax errors when SQL contains parentheses, arrays (ARRAY[...]), or single quotes. Bash interprets these characters before psql sees them.
>
> **Solution: Always use `psql -f file.sql` for complex SQL in scripts and cron.**

## What Fails

```bash
# DANGER — bash will interpret ( and ) as subshells, break on quotes
psql -h 127.0.0.1 -U user -d db -c "INSERT INTO t (tags) VALUES (ARRAY['a','b']);"
# Error: bash: syntax error near unexpected token `('
```

## What Works

```bash
# Write SQL to a file first, then execute
cat > /tmp/insert.sql << 'SQLEOF'
INSERT INTO t (tags) VALUES (ARRAY['a','b']);
SQLEOF
psql -h 127.0.0.1 -U user -d db -f /tmp/insert.sql
```

## For Multi-Step Operations (people + emails insert)

```python
import subprocess

# Build SQL in Python, write to file
sql_lines = []
for fn, ln, email in prospects:
    sql_lines.append(
        f"INSERT INTO people (first_name,last_name) VALUES ('{fn}','{ln}') RETURNING id;"
    )
# ... capture IDs, then build email inserts

with open('/tmp/bc_insert.sql', 'w') as f:
    f.write('\n'.join(sql_lines))

# Execute via -f flag (no shell escaping issues)
result = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "user", "-d", "db", "-f", "/tmp/bc_insert.sql"],
    capture_output=True, text=True, env={"PGPASSWORD": "secret", "PGPORT": ""}
)
```

## Key Points

1. **`-f file.sql`** bypasses all shell interpretation of SQL content
2. **`env={}`** in subprocess sets env vars without affecting the shell
3. **`PGPORT=""`** is critical — system may have `PGPORT=6432` set but Postgres listens on 5432. Empty string causes psql to use the compile-time default port.
4. **`ON CONFLICT DO NOTHING`** prevents duplicate email errors without pre-checking

## Verified

- Session: Business Credit Scout Sep 18 (14 inserts via -f pattern, 0 errors)
- Related: HN about-field extraction, GitHub commit email pipelines