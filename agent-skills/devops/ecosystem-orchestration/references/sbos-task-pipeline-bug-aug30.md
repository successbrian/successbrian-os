# SBOS Task Pipeline Bug — Aug 30, 2026

## Problem

`scripts/financial/create_tasks.py` was inserting tasks into the wrong table.

- **Dead table:** `public.tasks` — 8,297 pending tasks that will never execute. The `task-dispatcher` service reads only from `successbrian_os.tasks`.
- **Live table:** `successbrian_os.tasks` — where tasks MUST be inserted for the dispatcher to process them.

## Detection

```sql
-- Dead table (public.tasks) — tasks here are never picked up
SELECT status, COUNT(*) FROM public.tasks GROUP BY status;
-- Result: 8,297 pending, 0 in last 24h

-- Live table (successbrian_os.tasks) — what the dispatcher actually reads
SELECT status, COUNT(*) FROM successbrian_os.tasks WHERE created_at > NOW()-INTERVAL '24 hours' GROUP BY status;
-- Result: 0 in last 24h (pipeline stalled)
```

## Root Cause

`create_task()` used unqualified `INSERT INTO tasks (...)` which resolved to `public.tasks`. The dispatcher reads `successbrian_os.tasks` only.

## Fix Applied (Aug 30, 2026)

Patched `create_task()` in `scripts/financial/create_tasks.py`:
- Schema-qualified INSERT: `INSERT INTO successbrian_os.tasks (...)`
- Removed columns not in target schema: `entity_type`, `entity_id`, `worker_type`, `due_date`
- `successbrian_os.tasks` column set: `id, title, description, priority, status, assigned_to, assigned_by, source_outbox_id, completed_at, created_at`

## Prevention Rule

Always schema-qualify the task INSERT and verify column existence:
```sql
-- Correct
INSERT INTO successbrian_os.tasks (title, description, priority, status, assigned_to, assigned_by) ...

-- WRONG — resolves to public.tasks
INSERT INTO tasks (...)
```
