# altair.agent_dreams — LIVE schema correction (verified Aug 31 2026)

The SKILL.md "Write Dream" section and the "wrong column names" pitfall carry a STALE schema.
Both were written against an older `agent_dreams` shape and will fail if followed verbatim.

## Verified live via `\d altair.agent_dreams`

Table lives in the **`ecosystem_central`** database, schema `altair` (i.e. `ecosystem_central.altair.agent_dreams`).
It is **NOT** in `llm_trainer` and **NOT** in the `altair` database (the Aug 31 migration note "altair DB
still owns agent_dreams" is wrong — only `knowledge_bridge` and personal-context tables live there).

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK, auto |
| agent_name | text | not null |
| dream_type | text | not null — e.g. `anythingllm_conflict_audit`, `daily_dream`, `3am_dream` |
| summary | text | not null |
| details | text | the detailed body (older notes called this `full_log`) |
| metrics | jsonb | structured findings (older notes called this `key_findings text[]`) |
| created_at | timestamptz | default now() (older notes called this `dream_at`) |

**There is NO `category`, `full_log`, `key_findings`, or `dream_at` column.**

## Correct INSERT

```sql
-- Write to /tmp/altair-dream.sql, then:
-- PGPASSWORD='Writer2026X' psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -f /tmp/altair-dream.sql
INSERT INTO altair.agent_dreams (agent_name, dream_type, summary, details, metrics)
VALUES (
  'altair',
  'anythingllm_conflict_audit',
  $$AnythingLLM 6am Conflict Audit — YYYY-MM-DD — X conflicts found, Y queued for Brian.$$,
  $$## Full audit log

Details here...$$,
  '{"conflicts_found": 2, "files_flagged": 3, "questions_queued": 2}'::jsonb
);
```

## Notes

- `metrics` is `jsonb` — pass a JSON object string, NOT a `text[]` array.
- Use PostgreSQL dollar-quoting (`$$...$$`) for `summary`/`details` strings that contain apostrophes.
- Verify before writing: `PGPASSWORD='Writer2026X' psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -c "\d altair.agent_dreams"`.
