# Second Brain & Knowledge Bridge Writeback Template

Verified working as of Sep 16 2026 07:43 CDT. Use this pattern for mandatory session write-backs.

## Key Insight

`altair` is the **database name**, not a schema. The `second_brain` and `knowledge_bridge` tables live in the `public` schema of the `altair` database — NOT in `people_unified`.

## Connection

```python
import psycopg2
conn = psycopg2.connect(host='127.0.0.1', port=5432, dbname='altair', user='successbrian', connect_timeout=5)
cur = conn.cursor()
```

Or via psql:
```bash
psql -h 127.0.0.1 -p 5432 -d altair -U successbrian
```

## Second Brain INSERT

Table: `public.second_brain` (in `altair` database)

Columns: `topic`, `category`, `content`, `confidence`, `source`, `verification`, `confirmed_at` (default now()), `expires_at` (default now() + 30 days), `tags` (text[]), `session_id`, `created_at` (default now()), `id` (serial PK)

```python
cur.execute("""
INSERT INTO public.second_brain (topic, category, content, confidence, source, verification, tags)
VALUES (%s, %s, %s, %s, %s, %s, %s)
""", (
    'short-label',
    'ops',
    'what was learned',
    '0.95',
    'source',
    'verified',
    ['tag1', 'tag2'],
))
conn.commit()
```

## Knowledge Bridge INSERT

Table: `public.knowledge_bridge` (in `altair` database)

Columns: `id` (serial PK), `target`, `source`, `message`, `created_at` (default now()), `resolved_at`, `resolved_by`

```python
cur.execute("""
INSERT INTO public.knowledge_bridge (target, source, message, created_at)
VALUES (%s, %s, %s, %s)
""", (
    'all',
    'enrichment-service-monitor',
    'Status message',
    datetime.now(),
))
conn.commit()
```

## Common Mistakes

- **Wrong database**: `altair.second_brain` (schema-qualified) → `relation "altair.second_brain" does not exist`. Must connect to `altair` DB, then use `public.second_brain`.
- **Wrong column names**: `title`, `note` → use `topic`, `category`, `content`.
- **Wrong database for monitor queries**: The monitor's `get_pending_tasks_for_service()` queries `people.tasks` in `people_unified`, NOT `ecosystem_central`.
