# Question Engine Bridge — Aug 30, 2026

## Context

This was a **post-migration bridge gap** — the schema migration (ecosystem-schema-migration skill) created `ecosystem_central.public.questions` as the unified questions table, but the write-side wasn't updated.

## The Gap

| Writer | Old Target | New Target |
|--------|------------|------------|
| 6am AnythingLLM audit cron | `altair.question_engine` | `ecosystem_central.public.questions` |
| 9am morning huddle cron | `altair.question_engine` | `ecosystem_central.public.questions` |
| 8am dream cycle cron | `altair.question_engine` | `ecosystem_central.public.questions` |
| Weekly goals review cron (SELECT) | `altair.question_engine` | `ecosystem_central.public.questions` |
| 3 skill docs | `altair.question_engine` | `ecosystem_central.public.questions` |
| 2 reference docs | `altair.question_engine` | `ecosystem_central.public.questions` |

The router (`question_loop.py`) was already correct — it reads `ecosystem_central.public.questions`.

## Migration Details

- **3 rows migrated** from `altair.question_engine` → `ecosystem_central.public.questions` (IDs 441, 442, 443)
- **Original rows preserved** in `altair.question_engine_backup` / `_backup2` (dropped after verification)
- **Old table dropped**: `DROP TABLE altair.question_engine CASCADE`

## Credentials

```bash
psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -c "..."
# Password: Writer2026X
```

## New INSERT Syntax

```sql
INSERT INTO ecosystem_central.public.questions
    (question_text, source_agent, source_type, confidence_signal, routed_to, status, priority, context, created_at, updated_at, heartbeat_at)
VALUES
    ('question', 'altair', 'agent_uncertainty', 0.8, 'unrouted', 'open',
     CASE 'medium' WHEN 'low' THEN 30 WHEN 'medium' THEN 50 WHEN 'high' THEN 70 ELSE 50 END,
     to_jsonb('{"category": "maintenance", "priority_level": "medium", "target_agent": "brian", "context_note": "Conflict resolution"}'::text),
     now(), now(), now());
```

## Key Lesson

**Schema migration ≠ write-side migration.** Always verify:
1. Every cron prompt that INSERTs
2. Every skill that provides INSERT templates
3. Every reference doc with SQL examples
4. Any standalone .sql scripts
5. Any agent prompt templates

Until the last `INSERT INTO` points at the new table, the migration is incomplete.