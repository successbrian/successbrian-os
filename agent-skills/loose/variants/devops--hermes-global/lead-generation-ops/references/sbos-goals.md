# SBOS Goals System (Absorbed from sbos-goals)

> **Reference for lead-generation-ops.** This documents the SuccessBrian OS (SBOS) PostgreSQL-backed goal → task → feedback system that the lead generation pipeline reports through.

## Architecture

High-level objectives, derived tasks, and agent feedback live in the `sbos` schema of `leads_db` on K11-Alpha (100.118.53.47:5432).

```
sbos.goals → Altair+Lyra → sbos.tasks → A2A dispatch → agent does work → sbos.task_reports + A2A summary
```

## Schema (leads_db.sbos.*)

Five tables: `sbos.agents`, `sbos.goals`, `sbos.tasks`, `sbos.task_reports`, `sbos.event_log`.

### sbos.goals
Fields: `title`, `description`, `category`, `priority`, `status`, `owner`, `target_date`. Statuses: active, paused, completed, cancelled. Categories: lead_gen, enrichment, content, crypto, mlm, infrastructure, revenue, sales.

### sbos.tasks
Derived from goals. Fields: `goal_id` (FK), `title`, `description`, `assigned_to`, `assigned_by`, `status`, `batch`, `instructions` (JSONB), `priority`. Statuses: pending, in_progress, completed, partial, failed, cancelled.

### sbos.task_reports
Agent feedback. Fields: `task_id` (FK), `agent_name`, `status` (success/partial/failure), `summary` (text), `details` (JSONB). Auto-fires event_log entry on INSERT.

### sbos.event_log
Immutable audit trail. Fields: `goal_id`, `task_id`, `agent_name`, `event_type`, `description`, `metadata` (JSONB), `created_at` (auto).

### Auto-Logging
- Triggers on tasks and goals auto-set `updated_at` and log events.

## Workflow

1. Goals seeded into sbos.goals (from ecosystem_goals docs, meghan directives)
2. Altair/Lyra read goals → create tasks
3. Dispatch tasks via A2A with PG reference
4. Agent reads tasks → does work → writes report → updates task status
5. Altair/Lyra review reports via PG queries

## Reporting Protocol

When agent receives a task:
1. `INSERT INTO sbos.task_reports` with structured details
2. `UPDATE sbos.tasks SET status = '...'`
3. Send A2A notification to dispatcher

### Report Status Values

| Status | Meaning |
|--------|---------|
| success | All items completed cleanly |
| partial | Some items failed/skipped |
| failure | Nothing useful produced |

### details JSONB Structure

```json
{
  "processed": 500, "succeeded": 42, "failed": 3,
  "elapsed_s": 1200,
  "errors": [{"record_id": 101, "error": "rate limited"}],
  "new_data": {"emails_found": 42, "profiles_found": 18}
}
```

## PG Connection

```bash
leads_db on K11-Alpha (100.118.53.47:5432)
User: gamma_fleet
Schema: sbos

PGPASSWORD="gamma_access_2026" psql -h 100.118.53.47 -p 5432 -U gamma_fleet -d leads_db
```

## Initial Deployment (Jun 8, 2026)

- 12 goals seeded (critical path, lead gen, enrichment, content, crypto)
- 5 tasks for Vera (enrichment-wave-1): Holehe + Maigret on leads_raw, leads_enriched
- 14 agents in sbos.agents
- Foxtrot4 benchmark was Task 5 (run first!)

## Pitfalls

1. **Agent must have PG access** to read tasks/reports. Remote agents without PG use A2A-only path (Altair mediates).
2. **Task duplication** — Check existing tasks before creating new ones.
3. **Status lifecycle** — pending → in_progress → completed|partial|failed|cancelled. Never skip statuses.
4. **No DELETE on reports** — Append-only. INSERT correction rather than deleting.
5. **Batch coordination** — Don't assign two agents tasks from same batch unless designed for parallel.
6. **Foxtrot4 single-node** — All OSINT enrichment runs on Foxtrot4. Benchmark before scaling.
