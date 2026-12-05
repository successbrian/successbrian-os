# altair.second_brain schema (verified live, 2026-09-15)

Captured via `\d altair.second_brain` against `ecosystem_central`. Use this to
write ingest scripts (like `gemini_ingest.py`, `sbos_note.py`) without
re-inspecting the schema each time.

## Columns

| Column | Type | Nullable | Default |
|---|---|---|---|
| id | bigint | not null | nextval('second_brain_id_seq') |
| topic | text | not null | (none — required) |
| category | text | not null | 'general' |
| content | text | not null | (none — required) |
| confidence | text | not null | 'high' |
| source | text | yes | (none) |
| verification | text | not null | 'direct_query' |
| confirmed_at | timestamptz | not null | now() |
| expires_at | timestamptz | not null | (none — required) |
| session_id | text | yes | (none) |
| tags | text[] | yes | (none) |
| created_at | timestamptz | not null | now() |
| updated_at | timestamptz | not null | now() |

## Indexes / trigger

- PK: `second_brain_pkey` (id)
- `idx_second_brain_category`, `idx_second_brain_expires`, `idx_second_brain_topic`
- `idx_second_brain_tags` (gin, on tags)
- Trigger `trg_second_brain_updated` -> `update_second_brain_timestamp()` (auto-bumps `updated_at`)

## Connect

```python
import psycopg2
DB_HOST = "100.118.53.47"
DB_NAME = "ecosystem_central"
DB_USER = "successbrian"
def conn():
    # password resolved via ~/.pgpass (libpq) — NO password arg
    return psycopg2.connect(host=DB_HOST, dbname=DB_NAME, user=DB_USER)
```

## Working INSERT (gemini ingest pattern)

```sql
INSERT INTO altair.second_brain
    (topic, category, content, confidence, source, verification,
     expires_at, session_id, tags)
VALUES (%s, 'gemini', %s, 'medium', 'gemini', 'unverified',
        now() + interval '90 days', 'gemini-manual-loop',
        ARRAY['gemini','unverified','manual-loop'])
RETURNING id;
```

Notes:
- `topic` and `content` are NOT NULL with no default — always supply both.
- `expires_at` is NOT NULL with no default — always supply (e.g. `now() + interval`).
- If `--topic` is omitted from `gemini_ingest.py`, it falls back to `content[:80]`.

## Cleanup probe (to confirm no leftover test rows)

```sql
SELECT count(*) FROM altair.second_brain
WHERE session_id = 'gemini-manual-loop' AND content LIKE 'hermes-verify%';
```
