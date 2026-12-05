# Bulk Insert via subprocess psql — Pattern

When execute_code is unavailable (cron mode) and you need to insert many rows into PostgreSQL from Python, use subprocess.run() with psql -c.

## PostgreSQL Array Format

text[] columns require PostgreSQL array literal format {a,b,c}, NOT JSON ["a","b","c"].

- json.dumps produces invalid PG array — INSERT silently fails or stores NULL
- Correct: "{" + ",".join(items) + "}" produces {a,b,c}
- Best: psycopg2 parameter binding when available

## Handling Duplicates

INSERT fails on conflict. Use DELETE-then-INSERT for full replacement.

## Parsing COUNT Output

psql -t -A gives tab-separated output without headers/rows. Last non-empty line is the count. Use subprocess.run with -t -A flags and parse stdout.strip().split('\n')[-1].

## Verify After Bulk Write

Immediately re-query counts after bulk inserts to confirm rows landed. Assert count matches expected.

## Connection in Cron Context

Always override PGPORT=5432 when running psql from cron/subprocess. See references/pgport-env-conflict-diagnostic.md for full diagnostic.