# Prospector Bulk Insert Patterns — Fresno Nashville Search Cycle (Sep 02, 2026)

## Session Context
Ran Oliabo Nashville search cycle for Fresno metro area on Sep 02, 2026. NPI Registry API was saturated (spot check: 503 results across 9 queries = 100% dup). Focused on orphan reconciliation which yielded +11 new pipeline links via batch of 500 LIMIT.

## Key Learning: Avoid "Argument list too long" in Prospect Inserts

When attempting to insert prospects directly into `people_unified.people` using large batch INSERT statements, encountered:
```
OSError: [Errno 7] Argument list too long: 'psql'
```

This occurred when trying to construct a single SQL statement with thousands of VALUES tuples:
```sql
INSERT INTO people.people (first_name, last_name, ...) 
VALUES 
  ('John', 'Doe', ...),
  ('Jane', 'Smith', ...),
  ... -- 2891 tuples caused argument list too long
```

## Recommended Pattern: Batched Inserts with LIMIT

Use batched inserts of 500 records or less to avoid command length limits:

```sql
-- Insert prospects in batches of 500
INSERT INTO people.people 
  (first_name, last_name, primary_email, lead_score, status, occupation, city, state, country, source, sources, created_date, extra_data)
VALUES 
  -- Batch 1: records 1-500
  ('John', 'Doe', '', 55, 'suspect', 'Occupation', 'Fresno', 'CA', 'US', 'nashville_search', ARRAY['nashville_search'], NOW(), '{}'),
  ... -- up to 500 records
  ('Jane', 'Smith', '', 55, 'suspect', 'Occupation', 'Clovis', 'CA', 'US', 'nashville_search', ARRAY['nashville_search'], NOW(), '{}')
ON CONFLICT DO NOTHING;

-- Batch 2: records 501-1000
INSERT INTO people.people 
  (first_name, last_name, primary_email, lead_score, status, occupation, city, state, country, source, sources, created_date, extra_data)
VALUES 
  ... -- next 500 records
ON CONFLICT DO NOTHING;
```

## Alternative: psycopg2 StringIO + COPY Pattern (Preferred)

For largest efficiency and reliability, use the psycopg2 StringIO COPY pattern (as documented in prospecting-cycle-execution skill):

```python
from io import StringIO
import psycopg2

conn = psycopg2.connect(host=PG_HOST, user=PG_USER, password=PG_PASS, dbname=DB)
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS _temp_leads;")
cur.execute("""
    CREATE TEMP TABLE _temp_leads (
        first_name text, last_name text, city text, state text, 
        primary_email text, source text, lead_score smallint, 
        occupation text, status text
    ) ON COMMIT DROP;
""")

buf = StringIO()
for lead in leads:
    buf.write(f"{lead['first_name']}\\t{lead['last_name']}\\t{lead['city']}\\t{lead['state']}\\t{lead.get('email','')}\\t{lead['source']}\\t{lead.get('score',30)}\\t{lead.get('occupation','')}\\t{lead.get('status','suspect')}\\n")
buf.seek(0)
cur.copy_from(buf, "_temp_leads", columns=("first_name","last_name","city","state","primary_email","source","lead_score","occupation","status"))

cur.execute("""
    INSERT INTO people.people (first_name, last_name, city, state, primary_email, source, lead_score, occupation, status)
    SELECT first_name, last_name, city, state, primary_email, source, lead_score, occupation, status
    FROM _temp_leads t
    WHERE NOT EXISTS (
        SELECT 1 FROM people.people p
        WHERE LOWER(p.first_name)=LOWER(t.first_name)
          AND LOWER(p.last_name)=LOWER(t.last_name)
          AND LOWER(p.city)=LOWER(t.city)
          AND p.state=t.state
    )
    ON CONFLICT DO NOTHING
    RETURNING id, first_name, last_name;
""")
inserted = len(cur.fetchall())
conn.commit()
```

## Validation: Always Verify Insert Counts

After inserting, verify the actual insert count to prevent over-reporting due to conflicts:

```python
# Method 1: Before/after count comparison
before_count = psql_unified("SELECT COUNT(*) FROM people.people WHERE source = 'nashville_search';")
# ... perform insert ...
after_count = psql_unified("SELECT COUNT(*) FROM people.people WHERE source = 'nashville_search';")
actual_inserted = int(after_count) - int(before_count)

# Method 2: Use RETURNING with proper parsing (avoid psql output mixing)
cur.execute("INSERT INTO people.people ... RETURNING id;")
# Parse only first line of output to avoid mixing with "INSERT 0 1" status
returned_ids = [line.strip().split('\n')[0] for line in cur.fetchall() if line.strip()]
actual_inserted = len(returned_ids)
```

## Session-Specific Validation (Sep 02, 2026)

During the Sep 02, 2026 Nashville search cycle:
- NPI spot check fetched 2891 providers across 9 queries
- Direct insert attempt failed with "Argument list too long" 
- Orphan reconciliation batch of 500 succeeded: +11 new pipeline links
- Confirmed pattern: batched operations of 500 records or less are reliable for large-table operations in cron mode

## References
- prospectsing-cycle-execution skill: Database Bulk Inserts section
- fresno-cron-execution skill: PostgreSQL Performance Patterns (Aug 24, 2026) 
- sep03-2026-nashville-cycle-results.md: Orphan reconciliation yield details