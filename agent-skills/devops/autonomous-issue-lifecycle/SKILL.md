---
name: autonomous-issue-lifecycle
description: State machine for autonomous issue lifecycle.
version: 1.0.0
tags:
  - autonomy-governance
  - sbos-orchestration
  - issue-tracking
  - state-machine
author: Altair + Session Design
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Autonomous Issue Lifecycle — State Machine Design

**Purpose**: Design a minimal robust state machine for persistent ecosystem autonomy that integrates with live DB schemas for issue discovery, confidence gating, initiative/goal/project/task linkage, stuck decomposition, deduplication, and closure lessons.

**When to use**: When implementing or reviewing autonomous issue handling across the SuccessBrian ecosystem. This skill provides the authoritative path for how discovered issues flow through the system.

---

## 1. Live DB Schema Reference (Verified Column Names)

### Core Tables

| Table | Key Columns | Notes |
|-------|-------------|-------|
| `altair.public.issues` | `id`, `title`, `domain`, `severity` (`critical`/`high`/`medium`/`low`), `status` (`open`/`in_progress`/`resolved`/`wont_fix`), `discovered_at`, `resolved_at`, `resolution_notes`, `related_event_ids` | Primary issue registry |
| `ecosystem_central.public.initiatives` | `id`, `name`, `type` (`ongoing`/`finite`), `status`, `priority`, `budget_amount`, `budget_spent`, `budget_period`, `currency` | High-level umbrella for goals |
| `ecosystem_central.public.goals` | `id`, `title`, `description`, `status`, `priority`, `source`, `source_id`, `created_by`, `initiative_id`, `progress_pct` | Linked to initiatives |
| `ecosystem_central.public.projects` | `id`, `goal_id`, `title`, `description`, `status`, `priority`, `lead_agent`, `progress_pct` | Linked to goals |
| `ecosystem_central.successbrian_os.tasks` | `id`, `title`, `description`, `priority`, `status`, `assigned_to`, `assigned_by`, `goal_id`, `project_id`, `target_date`, `original_date`, `gate_key`, `progress_pct`, `estimated_hours`, `actual_hours`, `task_notes`, `updated_at`, `stale_flag` | **LIVE task table** — read by task-dispatcher.service |
| `altair.public.knowledge_bridge` | `id`, `target`, `source`, `message`, `created_at`, `resolved_at`, `resolved_by` | Research findings storage |
| `ecosystem_central.public.brian_goals` | `id`, `goal_name`, `goal_slug` (unique), `category`, `priority`, `status`, `progress_pct`, `target_date`, `budget_allocated`, `success_metrics` (jsonb) | Brian's personal goals |

> **Critical**: Do **not** use `ecosystem_central.public.tasks` — it is a dead table. All write operations must go to `successbrian_os.tasks`.

---

## 2. State Machine Transitions

```
START: Issue Discovery
   ↓
┌─────────────────────────────┐
│ 1. Create altair.issues     │  title, domain, severity, discovered_at
└───────────────┬─────────────┘
                ↓
   ┌────────────────────────────────────────────────────────┐
   │ 2. Confidence Gating                                   │
   │   ≥90% certainty → Execute immediately                 │
   │   80-89% → Research task (successbrian_os.tasks)       │
   │   <80% → Decompose into sub-tasks                      │
   └───────────────────┬────────────────────────────────────┘
                       ↓
   ┌────────────────────────────────────────────────────────┐
   │ 3. Initiative/Goal/Project/Task Linkage                │
   │   Map issue → initiative → goal → project → task      │
   │   CREATE if not exists, FK chain must be valid        │
   └───────────────────┬────────────────────────────────────┘
                       ↓
   ┌────────────────────────────────────────────────────────┐
   │ 4. Stuck Decomposition                                 │
   │   Task unchanged >24h → mark stale_flag='stuck'          │
   │   Break into 2-3 sub-tasks, create blocker issue        │
   └───────────────────┬────────────────────────────────────┘
                       ↓
   ┌────────────────────────────────────────────────────────┐
   │ 5. Deduplication                                       │
   │   Check title+severity against recent issues/tasks     │
   │   Skip INSERT if duplicate found                        │
   └───────────────────┬────────────────────────────────────┘
                       ↓
   ┌────────────────────────────────────────────────────────┐
   │ 6. Closure Lessons                                       │
   │   On completion → knowledge_bridge with lessons         │
   │   Update progress_pct, close issue if resolved          │
   └───────────────────┬────────────────────────────────────┘
                       ↓
   END: Steady-state maintained
```

---

## 3. Confidence Thresholds

| Agent | Certainty Threshold | Action |
|-------|---------------------|--------|
| Altair | ≥90% | Execute immediately, write to knowledge_bridge |
| Altair | 80-89% | Flag + research task |
| Altair | <80% | Decompose into sub-tasks |
| Non-Altair | 100% | Only act at 100% certainty; below → research task for Altair |

---

## 4. Deduplication Strategy

```sql
-- Issue deduplication (30-day window)
SELECT id, title FROM altair.public.issues 
WHERE title ILIKE '%<keyword>%' 
  AND severity = '<severity>'
  AND discovered_at > NOW() - INTERVAL '30 days';

-- Task deduplication (within same goal)
SELECT id, title FROM ecosystem_central.successbrian_os.tasks 
WHERE title ILIKE '%<keyword>%' 
  AND goal_id = <goal_id> 
  AND status IN ('pending', 'in_progress');
```

If match found → skip INSERT, log duplicate event.

---

## 5. Verification Plan

| Step | Test | Tool |
|------|------|------|
| 1 | Schema audit | `psql -c "\d <table>"` |
| 2 | Insert test issues | `INSERT INTO altair.public.issues (...) VALUES (...) RETURNING *;` |
| 3 | Goal-project-task chain | Verify FK constraints via INSERT sequence |
| 4 | Task insertion (successful columns only) | Use `successbrian_os.tasks` with required columns |
| 5 | Deduplication query | Run SELECT against known duplicates |
| 6 | Stuck detection | Query tasks with `updated_at < NOW()-INTERVAL '24 hours'` |
| 7 | Closure lessons | Verify knowledge_bridge INSERT after task completion |
| 8 | End-to-end dry-run | Transaction scripts, rollback after verify |

---

## 6. Pitfall Warnings

- **psycopg2 named params fail** → Use `%s` positional with tuple args, never `:param`
- **datetime objects not JSON serializable** → Use `json.dump(data, cls=SafeEncoder)`
- **Trigger function missing** → `altair.resolve_issue_when_task_completes()` is referenced but does NOT exist in `altair` schema — need to create or remove trigger
- **Three task tables exist** → Only `successbrian_os.tasks` is active; `public.tasks` is dead (used by inactive services)
- **worker_type FK constraint** → Must be valid type: `altair`, `analyst`, `dealsdesk`, `developer`, `fixer`, `monitor`, `oliabo-lead`, `orchestrator`, `scout`, `writer`