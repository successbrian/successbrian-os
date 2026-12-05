# Task Table Consolidation Pattern (Aug 30, 2026)

## What Actually Happened

1. Consolidated three task tables into one canonical location: `successbrian_os.tasks`
2. Moved `altair.sbos_goals`, `altair.sbos_projects`, `altair.goal_push_log` → `successbrian_os.*`
3. Dropped the duplicate `altair.sbos_tasks` (migrated all data first)
4. Killed `create_tasks.py` cron — no-LLM garbage generator
5. Added `sbos_task_maintenance.py` — daily hygiene cron at 3am
6. Added `idx_sbos_projects_goal_id` and `idx_tasks_goal_id` indexes

## Final Schema

```
successbrian_os.sbos_goals      — 10 goals
successbrian_os.sbos_projects   — 13 projects
successbrian_os.tasks           — 323 live (after archive)
successbrian_os.goal_push_log  — audit trail
successbrian_os.v_sbos_dashboard — view joining all three
```

`altair.question_engine` stays in `altair` (postgres-owned, cannot move). question_loop bridges to `public.questions` for processing.

## Anti-Pattern: No-LLM Task Creation

**The tell:** API key is empty or `""`, script generates tasks on a schedule without checking if they're needed, tasks have generic "Execute: [action]" titles, no worker ever completes them.

**Real examples found today:**
- `meghan-fixer-1`: `create_tasks.py` runs 6x/day, empty DeepSeek key, generates 100 "Execute: A2A Hub Hardening" tasks per run. Created 4,500+ pending in one day. All dead.
- `oliabo-lead`: creates tasks but has no completion loop. 2,601 pending, 267 done (all from Aug 17-18).
- `lyra`: 71 "Execute: n8n VPS Orchestration Hub" style tasks created in 1 hour, zero completed.

**Prevention:** Any script that creates tasks MUST have an LLM call in the same run. If the LLM fails, skip task creation. Tasks must have a matching completion loop in the same agent.

## Quick Audit Recipe

```sql
-- Task volume by worker, last hour (who's spamming?)
SELECT assigned_to, COUNT(*) as count, MAX(created_at) as newest
FROM successbrian_os.tasks
WHERE created_at > NOW() - INTERVAL '1 hour'
  AND status = 'pending'
GROUP BY assigned_to
ORDER BY count DESC;

-- Completion ratio (healthy workers complete tasks, broken ones don't)
SELECT assigned_to,
  COUNT(*) FILTER (WHERE status = 'pending') as pending,
  COUNT(*) FILTER (WHERE status = 'done') as done,
  COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '1 hour') as created_last_hour
FROM successbrian_os.tasks
GROUP BY assigned_to;
```

Healthy worker: high `done` relative to `pending`. Broken worker: pending grows, done stays at 0.

## Schema Migration Steps

If you need to move more tables to `successbrian_os`:

```sql
-- 1. Check FK dependencies before moving
SELECT conname, conrelid::regclass as from_table, confrelid::regclass as to_table
FROM pg_constraint
WHERE confrelid IN (SELECT oid FROM pg_class WHERE relname IN ('table1','table2'));

-- 2. Move tables
ALTER TABLE altair.table_name SET SCHEMA successbrian_os;

-- 3. Update all script references
sed -i 's/altair\.table_name/successbrian_os.table_name/g' $(find /home/successbrian /home/dealsdesk -name "*.py" -not -path "*/.*")

-- 4. Update SKILL.md and MEMORY.md references

-- 5. Verify no orphaned FKs
SELECT tc.constraint_name, tc.table_schema||'.'||tc.table_name as referencing,
       ccu.table_schema||'.'||ccu.table_name as referenced
FROM information_schema.table_constraints AS tc
JOIN information_schema.constraint_column_usage AS ccu ON ccu.constraint_name = tc.constraint_name
WHERE tc.constraint_type = 'FOREIGN KEY'
  AND ((tc.table_schema = 'successbrian_os' AND ccu.table_schema NOT IN ('successbrian_os','public','pg_catalog'))
       OR (ccu.table_schema = 'successbrian_os' AND tc.table_schema NOT IN ('successbrian_os','public','pg_catalog')));
```

## Index Checklist for SBOS Tables

```sql
CREATE INDEX IF NOT EXISTS idx_<table>_goal_id ON <table> (goal_id);     -- FK to goals
CREATE INDEX IF NOT EXISTS idx_<table>_status ON <table> (status);        -- filter by status
CREATE INDEX IF NOT EXISTS idx_<table>_assigned_to ON <table> (assigned_to); -- filter by worker
```

## Maintenance Script

`/home/successbrian/scripts/sbos_task_maintenance.py` — archive stale pending (> 7 days), delete old completed (> 90 days), vacuum. Crontab: `0 3 * * *`.
