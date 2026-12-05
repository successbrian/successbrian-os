# Second Brain (public.second_brain) Permission Pattern

**Discovered**: Sep 16 2026 — agent tried INSERT into `altair.second_brain` (wrong schema) and then `public.second_brain` as `memory_writer` (insufficient grants).

## Table Location

The second brain table is **`public.second_brain`** in the `altair` database, NOT `altair.second_brain`:

```sql
-- Correct (confirmed working):
SELECT * FROM public.second_brain;  -- schema=public, table=second_brain, db=altair

-- These FAIL:
SELECT * FROM altair.second_brain;   -- schema altair has no second_brain table
SELECT * FROM second_brain;           -- permission denied (memory_writer has no USAGE on schema public)
```

## Required GRANTs for memory_writer

The `memory_writer` role has DML grants on some tables but NOT on `public.second_brain` by default. Three GRANTs required (run once as postgres superuser):

```sql
GRANT USAGE ON SCHEMA public TO memory_writer;
GRANT ALL ON public.second_brain TO memory_writer;
GRANT ALL ON SEQUENCE public.second_brain_id_seq TO memory_writer;
```

Without the **sequence grant**, INSERTs fail with `permission denied for sequence second_brain_id_seq` even after table GRANT succeeds. This is a recurring gotcha — SERIAL/BIGSERIAL sequences are separate objects from their tables.

## Correct INSERT Template

Note the column names differ from what the second-brain skill's example SQL uses (`title`, `category`, `note`):

```sql
INSERT INTO public.second_brain
  (topic, category, content, confidence, tags, expires_at)
VALUES
  ('my-label', 'monitor', 'what was learned', '0.95', '{tag1,tag2}', '2026-12-16');
```

Actual columns (verified via \d public.second_brain):
- `id` (SERIAL, auto-increment)
- `topic` (varchar 255)
- `category` (varchar 100)
- `content` (text)
- `confidence` (varchar 20, default 'medium')
- `source` (varchar 255)
- `verification` (varchar 50, default 'inference')
- `confirmed_at` (timestamp)
- `expires_at` (timestamp, default now()+30 days)
- `tags` (text[])
- `session_id` (varchar 100)
- `created_at` (timestamp, default now())
