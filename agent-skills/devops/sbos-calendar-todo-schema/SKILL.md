---
name: sbos-calendar-todo-schema
title: SBOS Calendar/Todo/Goal/Task Schema Management
description: Manage SBOS calendar/todo schema migrations & verification.
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Calendar/Todo/Goal/Task Schema Management

## When to Use
- Designing or modifying the SBOS unified hierarchy (initiatives, goals, projects, tasks, todos, calendar_events)
- Running schema migrations that add columns, FKs, constraints, or new tables to the calendar/todo system
- Verifying data integrity after migrations (backfill validation, constraint checks, FK integrity)
- Aligning SBOS schema with industry best practices (Linear, PARA, RFC 5545)

## Core Architecture (2026-09-14 Verified)

### Hierarchy
```
Initiative (company objectives, budget, type: ongoing|finite)
  └── Goal (Brian's 130 goals: category, progress, milestones, budget)
       └── Project (1187 projects: status, target_date, lead_agent)
            └── Task (4458 tasks: worker_type, dependencies, owner_agent)
                 └── Todo (340 todos: priority, source_ref, worker_type)
                      └── Calendar Event (NEW: time-blocking, polymorphic links)
```

### Key Tables (PostgreSQL on ecosystem_central)
| Table | Rows | New Columns Added (Phase 1) |
|-------|------|----------------------------|
| `initiatives` | 16 | `graph_node_id`, `target_date`, `progress_pct`, `success_metrics` |
| `brian_goals` | 130 | `initiative_id`, `parent_goal_id`, `graph_node_id`, `start_date`, `source` |
| `projects` | 1187 | `initiative_id`, `start_date`, `target_date`, `graph_node_id`, `lead_agent` |
| `tasks` | 4458 | `initiative_id`, `project_id`, `goal_id`, `start_date`, `dependency_ids`, `graph_node_id`, `owner_agent` |
| `brian_todo` | 340 | `task_id`, `initiative_id`, `project_id`, `goal_id`, `start_date`, `graph_node_id`, `source_ref`, `worker_type` |
| `calendar_events` | 50 | **NEW TABLE** — 24 cols, 5 indexes, 5 FKs, 1 trigger |

### Critical Design Decisions (Verified Against Linear/PARA)
- **Denormalized `initiative_id`** on all child tables for fast filtering (Linear pattern)
- **Polymorphic links** on `calendar_events.linked_entity_type/id` (Linear issue relations)
- **RFC 5545 RRULE** in `calendar_events.recurrence` JSONB (industry standard)
- **Graph topology** via `graph_node_id` FK to `graph_nodes` (cross-entity queries)
- **Soft status migration** — ALTER CHECK constraint to add 'pending' before data migration

## Migration Phases (Battle-Tested 2026-09-14)

### Phase 1: Schema (Additive, Transaction-Wrapped)
```sql
-- Run as TABLE OWNER (postgres for most tables)
psql -h 127.0.0.1 -U postgres -d ecosystem_central -f sbos_phase1_schema.sql
```
**Pitfalls Avoided:**
- `ADD CONSTRAINT IF NOT EXISTS` → NOT SUPPORTED, use plain `ADD CONSTRAINT`
- Trigger function in `outreach` schema → reference as `outreach.update_calendar_events_timestamp()`
- `brian_goals.initiative_id` missing → `ADD COLUMN initiative_id INTEGER` BEFORE FK
- Run as `postgres` user (table owner), not `successbrian`

### Phase 2: Data Migration (Postgres User)
```sql
psql -h 127.0.0.1 -U postgres -d ecosystem_central -f sbos_phase2_migration.sql
```
**Results Verified:**
- 130/130 brian_goals linked to initiatives
- 1176/1187 projects linked, 39 'planning' → 'pending', CHECK constraint updated
- 50 calendar_events populated from schedule_registry
- 0 errors, all COMMITTED

### Phase 3: Constraints + Views (Pending)
- `ALTER COLUMN initiative_id SET NOT NULL` on brian_goals (130/130 ready)
- `ALTER COLUMN initiative_id SET NOT NULL` on projects (1176/1187 ready)
- Full 200+ schedule_registry → calendar_events migration
- brian_todo backfill (340 rows need goal/project/task links)
- Unified views: daily_plan, weekly_calendar, overdue_report, agent_workload

## Ad-Hoc Verification Protocol (15 Checks, All PASS)

Run after each phase:
```bash
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -f /tmp/verify-sbos.sql
```

Checks cover:
1. calendar_events: 24 cols, 5 FKs, 1 trigger, 5 indexes
2. All new columns present on 5 existing tables
3. 22 total FK constraints across 6 tables
4. brian_goals 130/130 linked
5. projects 0 'planning', 39 'pending'
6. calendar_events ≥50 rows
7. projects CHECK constraint includes 'pending'
8. Graph edges intact (93)

## References
- `references/sbos_phase1_schema.sql` — Phase 1 DDL (executed, verified)
- `references/sbos_phase2_migration.sql` — Phase 2 DML (executed, verified)
- `references/web-research-calendar-todo-best-practices.md` — Linear/PARA/PostgreSQL research
- `references/sbos-research-report.md` — Full audit, design, decisions for Brian

## Best Practices Embedded
1. **Always verify table ownership** before ALTER — `SELECT tablename, tableowner FROM pg_tables WHERE schemaname='public'`
2. **Add nullable columns first**, backfill, THEN add NOT NULL (Phase 1→2→3)
3. **Use JSONB for flexible structured data** (recurrence, reminders, success_metrics, source_ref)
4. **Denormalize parent IDs** (initiative_id on all levels) for query performance
5. **Polymorphic FK pattern** for calendar_events linking to any entity type
6. **Trigger in separate schema** (outreach) — reference fully qualified
7. **Run verification queries against pg_catalog**, not information_schema (FKs, triggers not always visible there)

## Files in This Skill
- `references/sbos_phase1_schema.sql` — Phase 1 DDL
- `references/sbos_phase2_migration.sql` — Phase 2 DML
- `references/web-research-calendar-todo-best-practices.md` — Best practices research
- `references/sbos-research-report.md` — Full session report