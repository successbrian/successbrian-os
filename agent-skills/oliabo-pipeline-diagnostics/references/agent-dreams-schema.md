# Agent Dreams Table Schema

## Schema (verified 2026-11-27)
- Table: `public.agent_dreams` in `ecosystem_central` DB
- Columns: `id` (integer PK), `agent` (varchar 100), `category` (varchar 50), `training_topic` (varchar 200), `title` (varchar 200), `content` (text), `key_findings` (text), `metadata` (jsonb), `created_at` (timestamp without time zone)

### CRITICAL — NO `dream` COLUMN
- Many sessions attempt `INSERT INTO public.agent_dreams (agent, dream, ...)` which throws ERROR
- Use `content` column for the dream body, not `dream`
- Correct insert: `INSERT INTO public.agent_dreams (agent, category, training_topic, title, content, created_at) VALUES (...)`

### Query pattern
```sql
SELECT agent, category, training_topic, title, content, key_findings, created_at
FROM public.agent_dreams
ORDER BY created_at DESC
LIMIT 10;
```
