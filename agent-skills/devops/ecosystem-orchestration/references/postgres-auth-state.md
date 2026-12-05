# PostgreSQL Auth State — Correct Pre-Flight Queries

Last verified: 2026-09-02 by Altair during :30 analysis session.

## Current Auth Reality

| User | Auth Method | DB | Status |
|------|-----------|-----|--------|
| `successbrian` | `.pgpass` file or explicit URL | `ecosystem_central` on 100.118.53.47 | ✅ Works |
| `memory_writer` | `.pgpass` | `people_unified` on 100.118.53.47 | ✅ Works |

**PGPASSWORD env var override — WARNING:** A stale `PGPASSWORD` env var in the shell will override `~/.pgpass` and cause `password authentication failed` on every psql call. This burns 3-5 tool calls before the real error is found.

**Two reliable connection patterns (pick one):**
```bash
# Option A: explicit URL (bypasses PGPASSWORD env override — RECOMMENDED for cron)
psql "postgresql://successbrian:Succe55Brian!2026@100.118.53.47:5432/ecosystem_central" -c "SELECT 1"

# Option B: unset PGPASSWORD first
unset PGPASSWORD && psql -h 100.118.53.47 -U successbrian -d ecosystem_central -c "SELECT 1"
```

## `.pgpass` File (current, verified Sep 02 2026)

Location: `~/.pgpass`
```"
127.0.0.1:5432:ecosystem_central:memory_writer:Mem0ry_Wr1t3!2026
127.0.0.1:5432:people_unified:memory_writer:Mem0ry_Wr1t3!2026
127.0.0.1:5432:lead_scraper:memory_writer:Mem0ry_Wr1t3!2026
100.118.53.47:5432:people_unified:successbrian:Succe55Brian!2026
100.118.53.47:5432:ecosystem_central:successbrian:Succe55Brian!2026
100.118.53.47:5432:leads_db:successbrian:Succe55Brian!2026
```

Key hosts: `127.0.0.1` (Tailscale on localhost) and `100.118.53.47` (Tailscale on people_unified).

## Connection Targets Summary

| DB | Host | User | Notes |
|----|------|------|-------|
| `ecosystem_central` | 100.118.53.47 | successbrian | successbrian_outbox lives here |
| `people_unified` | 100.118.53.47 | successbrian | people.people (209M rows), tasks, oliabo_leads |
| `leads_db` | 100.118.53.47 | successbrian | Deprecated — oliabo_leads moved to people_unified |

## Schema Discovery Pattern

If a table doesn't exist, discover with:
```sql
-- List tables in a schema
SELECT table_schema, table_name FROM information_schema.tables
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY table_schema, table_name;

-- Column names for a specific table
SELECT column_name, data_type FROM information_schema.columns
WHERE table_name = 'successbrian_outbox'
ORDER BY ordinal_position;
```

## successbrian_outbox — Correct Schema (verified repeatedly)

- **Database:** `ecosystem_central` (NOT `leads_db`)
- **Table:** `public.successbrian_outbox`
- **Columns:** `id` (bigint), `agent` (text), `message_text` (text), `urls` (text), `priority` (int), `telegram_message_id` (bigint), `telegram_chat_id` (bigint), `created_at` (timestamptz)
- **No `sent_at` column.** No `status` column. No `from` column.
- Delivery = `telegram_message_id IS NOT NULL`.
- Agent name in outbox: `dealsdesk`, `meghan-alpha`, `altair`, `lyra`, etc.
- **`agent='meghan'` returns 0 rows** — correct name is `meghan-alpha`.
- `ORDER BY` cannot reference SELECT-list aliases in this PG version — use `ORDER BY count(*) DESC` or wrap in subquery.

## AGENTS.md Discrepancies (Altair Profile)

The altair profile's `AGENTS.md` has wrong table/column names. Corrections:

```sql
-- knowledge_bridge — ACTUAL columns: id, target, source, message, created_at
SELECT id, target, source, LEFT(message, 200) AS preview, created_at
FROM altair.knowledge_bridge
WHERE target IN ('meghan-alpha', 'altair', 'all')
ORDER BY created_at DESC;

-- question_engine — ACTUAL: id, asker, target, question, answered_at, answer
SELECT id, asker, target, LEFT(question, 150) AS question, created_at
FROM altair.question_engine
WHERE target IN ('meghan-alpha', 'altair', 'all')
  AND answered_at IS NULL
ORDER BY created_at DESC;

-- agent_dreams — ACTUAL: id, agent, category, training_topic, title, content, key_findings, metadata, created_at
SELECT id, agent, category, LEFT(title, 100) AS title, created_at
FROM altair.agent_dreams
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;
```
