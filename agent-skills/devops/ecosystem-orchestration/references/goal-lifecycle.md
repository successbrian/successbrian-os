# Goal Lifecycle — SBOS Self-Healing Pattern
# Established Jul 28, 2026

## The Pattern

When Altair (or any scout agent) discovers an issue in the ecosystem, the correct response is NOT to fix it directly. It is to create a GOAL in SuccessBrian OS.

```
DISCOVERY → GOAL → PROJECT → TASK → CREWAI EXECUTION → COMPLETED
```

## Why Goals, Not Direct Fixes

1. **Persistence** — goals survive session restarts, agent crashes, and context loss
2. **Prioritization** — SBOS orders by CRITICAL > HIGH > MEDIUM > LOW, oldest first
3. **Accountability** — tasks get assigned to the RIGHT worker type, not whoever found it
4. **Visibility** — Brian can see all 135+ goals and what's being worked on
5. **Automatic execution** — CrewAI workers claim tasks and execute without human intervention

## Goal Creation Rules

- **Critical**: system-down issues (cron frozen, gateway dead, DB unreachable, pipeline zero output)
- **High**: significant degradation (stale counters, slow throughput, missing monitoring)
- **Medium**: improvements and optimizations
- **Low**: future aspirations, nice-to-haves

## The Orchestrator Pipeline

1. `create_tasks.py` (8x/day): active goals → projects (if none exist) → tasks (if project has none)
2. `assign_tasks.py`: pending tasks → assigned to correct worker type
3. `crewai_worker.py` (every 1 min, 5 tasks/cycle): claims highest-priority task, executes via CrewAI agent
4. `investigate_blockers.py`: detects stalled tasks

## CRITICAL-First Ordering

Goals and tasks MUST be ordered by:
```sql
ORDER BY 
  CASE priority WHEN 'critical' THEN 1 WHEN 'high' THEN 2 
                WHEN 'medium' THEN 3 WHEN 'low' THEN 4 END,
  created_at ASC
```

NOT `ORDER BY priority DESC` — that's alphabetical, putting MEDIUM before CRITICAL!

## Worker Assignment

Altair is a SCOUT, not a worker. The worker pool:
- developer/fixer → meghan-fixer-1
- analyst/monitor → meghan-monitor-1
- writer → meghan-writer-1
- scout → oliabo-lead
- orchestrator → lyra

Altair should NEVER appear in WORKER_PRIORITY or WORKER_SPECIALTY maps.

## Uncapped Execution Mode

When API credits are free (DeepSeek free tier), remove all caps:
- No per-cycle project limit
- No per-cycle task limit (5 → all)
- CrewAI worker runs every 1 minute instead of 2

When credits cost money, re-add caps: 5 projects/cycle, 5 tasks/cycle, 2-min intervals.
