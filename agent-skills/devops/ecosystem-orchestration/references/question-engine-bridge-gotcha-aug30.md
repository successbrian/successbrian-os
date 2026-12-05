# Question Engine Bridge Gotcha — Aug 30, 2026

## The Problem

Cron jobs and skills were inserting into `altair.question_engine` (local DB on localhost) while `question_loop.py` (the 15-min router) only reads `ecosystem_central.public.questions` (fleet DB at 100.118.53.47). Questions accumulated in the dead table for 10 days without being routed.

## What Was Broken

| Component | Where it pointed | Status |
|-----------|-----------------|--------|
| `question_loop.py` (router) | `ecosystem_central.public.questions` | ✅ Correct |
| 6am AnythingLLM audit cron | `altair.question_engine` | ❌ Wrong |
| 9am morning huddle cron | `altair.question_engine` | ❌ Wrong |
| 8am dream cycle cron | `altair.question_engine` | ❌ Wrong |
| Weekly goals review cron | `altair.question_engine` (SELECT) | ❌ Wrong |
| 3 skill docs + 2 reference docs | `altair.question_engine` | ❌ Wrong |

## Fix Applied

1. **Migrated 3 rows** from `altair.question_engine` → `ecosystem_central.public.questions` (IDs 441-443)
2. **Dropped `altair.question_engine`** table
3. **Updated 4 cron job prompts** with correct INSERT syntax + host/credentials
4. **Updated 5 skill/reference docs** with new INSERT pattern
5. **Cleaned up 5 stale `.sql` scratch files**

## New INSERT Pattern

```sql
INSERT INTO ecosystem_central.public.questions
    (question_text, source_agent, source_type, confidence_signal, routed_to, status, priority, context, created_at, updated_at, heartbeat_at)
VALUES
    ('Your question here', 'altair', 'agent_uncertainty', 0.8, 'unrouted', 'open',
     CASE 'medium' WHEN 'low' THEN 30 WHEN 'medium' THEN 50 WHEN 'high' THEN 70 ELSE 50 END,
     to_jsonb('{"category": "<category>", "priority_level": "<priority>", "target_agent": "brian", "context_note": "context"}'::text),
     now(), now(), now());
```

## Credentials

```bash
psql -h 100.118.53.47 -U memory_writer -d ecosystem_central
# password: Writer2026X
```

## Prevention Checklist

For any future schema migration, **verify every writer** before declaring done:
- [ ] Cron job prompts
- [ ] Skill SKILL.md files
- [ ] Reference .md files
- [ ] Standalone .sql scripts
- [ ] Any agent prompts that INSERT

A "migration complete" claim means nothing until the last INSERT statement points at the new table.