# SBOS action_items — real location (verified Aug 21 2026)

The heartbeat protocol (AGENTS.md) says "INSERT into public.action_items with proper
worker_type." That pointer is STALE. Chasing it cost ~4 lookups this session.

## Where it actually lives

```sql
-- Database: ecosystem_central  (NOT llm_trainer, NOT leads_db, NOT people_unified)
-- Schema:   altair             (also public, dealsdesk, pipeline have copies/tables)
SELECT table_schema || '.' || table_name
FROM information_schema.tables
WHERE table_name IN ('action_items', 'tasks');
-- ecosystem_central returns:
--   successbrian_os.tasks, public.action_items, public.tasks,
--   dealsdesk.tasks, altair.action_items, pipeline.tasks
```

## Correct schema — `ecosystem_central.altair.action_items`

| column | type | notes |
|--------|------|-------|
| id | int | serial PK |
| issue_id | (nullable) | optional link |
| action | text | **NOT NULL** — the description goes HERE |
| owner | text | worker name goes HERE (this is the "worker_type") |
| deadline | timestamptz | optional |
| status | varchar | default `'pending'` |
| huddle_session_id | (nullable) | |
| created_at / updated_at | timestamptz | default `now()` |

**There is NO `description` column and NO `worker_type` column.** Write the task text to
`action` and the worker name to `owner`.

```sql
INSERT INTO ecosystem_central.altair.action_items (action, owner, status)
VALUES ('AnythingLLM conflict audit: 1 stale-arch hit queued...', 'altair', 'pending');
```

## Other databases checked (do NOT look here)

- `llm_trainer` — has `altair.question_engine`, `altair.agent_dreams`, but NO
  `action_items` and NO `public.action_items`.
- `leads_db` / `sbos` — databases do not exist.
- `business_intelligence`, `goal_system`, `enrichment` — no `action_items`.

## Key lesson

The `action_items` table name appears in multiple schemas and multiple databases. Always
resolve the (database, schema, table) triple with `\dt` / `information_schema.tables`
before writing, and confirm the column list with `information_schema.columns` — never
trust a prose pointer like "public.action_items" from AGENTS.md or a heartbeat doc.
