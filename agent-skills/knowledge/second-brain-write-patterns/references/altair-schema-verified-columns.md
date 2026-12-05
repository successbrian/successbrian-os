# Verified Schema Map: altair.public Tables

Generated: 2026-09-19 00:33 CDT by Altair cron shift.

> **Pitfall**: `SOUL.md` table/column descriptions often don't match actual schema.
> ALWAYS run `psql -h /var/run/postgresql -U successbrian -d altair -c "\d tablename"` before querying.
> Wrong database (`altair` vs `ecosystem_central`) is the second most common error.

## Database routing

| Data type | Database |
|-----------|----------|
| Second brain, knowledge_bridge, action_items, agent_dreams, question_engine_backup | `altair` (default in SOUL.md connection string) |
| SBOS goals, sbostasks, initiatives | `ecosystem_central` (NOT in SOUL.md — easy to miss) |

## Verified column names (altair.public)

### second_brain
Relevant columns: `id`, `topic`, `category`, `content`, `confidence`, `source`, `verification`, `confirmed_at`, `expires_at`, `tags` (text[]), `session_id`, `created_at`, `access_count`, `last_accessed_at`, `last_reviewed_at`
NOTES: No `note` column (SOUL.md incorrectly references it). Uses `content`. Has `topic`/`category` for organization.

### knowledge_bridge
Relevant columns: `id`, `target`, `source`, `message` (not `content`), `created_at`, `resolved_at`, `resolved_by`
NOTES: No `content` column — query uses `message`.

### action_items
Relevant columns: `id`, `description` (not `title`), `domain`, `priority` (check: 'now'/'next_session'/'this_week'/'someday'), `status` (check: 'pending'/'in_progress'/'done'/'failed'), `assigned_to`, `created_at`, `source_event_id`, `worker_type`, `notified_at`, `result_text`
NOTES: Uses `description` not `title`. Priority constraint is limited to 4 values.

### agent_dreams
Relevant columns: `id`, `agent` (default 'real-estate-lead'), `category` (default 'training'), `training_topic`, `title`, `content` (not `dream_text`), `key_findings` (jsonb), `metadata` (jsonb), `created_at`
NOTES: No `dream_text` column — uses `content`. Has `agent` and `category` fields.

### question_engine_backup
Relevant columns: `id`, `question`, `target`, `created_at`, `answered_at`
NOTES: No `status` column — check `answered_at IS NULL` for unanswered instead.

## ecosystem_central.public tables (SBOS)

### goals
Key columns: `id`, `title`, `description`, `status` (check: active/completed/cancelled/blocked), `priority` (check: low/medium/high/critical), `progress_pct`, `initiative_id`, `task_count`, `active_task_count`, `created_at`, `updated_at`
FK: goals_initiative_id_fkey → initiatives(id)

### sbostasks
Key columns: `id` (bigint), `task_type` (check: goal_step/standalone/recurring/cron/n8n_workflow/n8n_node), `title`, `status` (check: pending/active/done/failed/blocked/cancelled), `priority` (1-10), `worker_type` (FK → delegation_worker_types), `assigned_to`, `goal_id`, `initiative_id`, `project_id`, `parent_task_id`, `progress_pct`, `description`, `schedule_cron`, `next_run_at`, `dependency_ids`, `created_at`
FK: sbostasks_worker_type_fkey → delegation_worker_types(worker_type)
NOTES: `worker_type` must be from `delegation_worker_types` table — 'manual' is NOT valid. Valid types: developer, scout, writer, analyst, monitor, fixer, orchestrator, dealsdesk, altair, oliabo-lead, dealsdesk-vision, n8n-builder, graph-architect, enrichment-orchestrator, revenue-scanner, decision-gate

## Common errors and fixes

| Error | Fix |
|-------|-----|
| `column "content" does not exist` in knowledge_bridge | Use `message` column |
| `column "note" does not exist` in second_brain | Use `content` column |
| `column "status" does not exist` in question_engine_backup | Use `answered_at IS NULL` for open questions |
| `column "title" does not exist` in action_items | Use `description` column |
| `column "dream_text" does not exist` in agent_dreams | Use `content` column |
| `relation "public.goals" does not exist` in altair | Goals are in `ecosystem_central` |
| `relation "public.sbostasks" does not exist` in altair | Tasks are in `ecosystem_central` |
| `Key (worker_type)=(manual) is not present` | Use valid worker_type from delegation_worker_types |

## Quick reference: correct DB + table + column

```sql
-- Second brain entries (altair)
SELECT id, topic, category, substr(content,120) as preview, confidence, tags
FROM public.second_brain ORDER BY created_at DESC LIMIT 10;

-- Knowledge bridge (altair) — use message not content
SELECT id, target, substr(message,150) as msg, created_at
FROM public.knowledge_bridge ORDER BY created_at DESC LIMIT 10;

-- SBOS goals (ecosystem_central)
SELECT id, title, status, priority, progress_pct
FROM public.goals ORDER BY created_at DESC LIMIT 10;

-- SBOS tasks (ecosystem_central) — worker_type must exist in delegation_worker_types
SELECT id, status, title, task_type, priority, worker_type
FROM public.sbostasks WHERE status IN ('pending','active') ORDER BY priority ASC;

-- Action items (altair) — use description not title
SELECT id, substr(description,120) as desc_text, domain, priority, status
FROM public.action_items ORDER BY created_at DESC LIMIT 10;
```
