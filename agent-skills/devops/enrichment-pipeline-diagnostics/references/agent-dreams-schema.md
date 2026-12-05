# agent_dreams Table Schema (altair database)

Verified working as of Sep 17 2026 02:45 CDT. Use this pattern for session dream writes.

## Connection

```bash
psql -h 127.0.0.1 -p 5432 -d altair -U successbrian
```

## Schema (from `\d public.agent_dreams`)

| Column | Type | Nullable | Default |
|--------|------|----------|---------|
| id | integer | not null | nextval('agent_dreams_id_seq') |
| agent | text | not null | 'real-estate-lead'::text |
| category | text | not null | 'training'::text |
| training_topic | integer | | |
| title | text | | |
| content | text | not null | |
| key_findings | jsonb | | '[]'::jsonb |
| metadata | jsonb | | '{}'::jsonb |
| created_at | timestamptz | | now() |

## Correct INSERT

```sql
INSERT INTO public.agent_dreams (agent, content)
VALUES ('altair', 'Session summary text')
RETURNING id;
```

## Common Mistakes (Sep 17 2026)

- **Wrong column**: `agent_name` → use `agent`
- **Wrong column**: `summary` → use `content`
- **Wrong database**: Connect to `altair` DB, then use `public.agent_dreams` (not `people_unified` or `ecosystem_central`)
- **Always verify**: `\d public.agent_dreams` before INSERT — schema can drift across migrations

## Related Tables (altair database)

| Table | Key Columns |
|-------|-------------|
| `public.second_brain` | `topic`, `category`, `content`, `confidence`, `source`, `verification`, `tags`, `expires_at` |
| `public.knowledge_bridge` | `target`, `source`, `message`, `created_at` |
| `public.agent_dreams` | `agent`, `content`, `category`, `title`, `key_findings`, `metadata` |

Use `second-brain-writeback-template.md` for `second_brain` and `knowledge_bridge` patterns.