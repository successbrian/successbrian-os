# CrewAI Worker Execution Layer

Added Jul 28, 2026. The ecosystem now has autonomous task execution via CrewAI agents.

## Architecture

```
SBOS Goal → Project (create_tasks.py, 8x/day)
  → Task (assigned to worker type)
    → CrewAI Agent (crewai_worker.py, every 1min, up to 5 tasks/cycle)
      → COMPLETED (results written back to task)
```

## Script: `/home/successbrian/scripts/financial/crewai_worker.py`

- Runs from system crontab every minute
- Processes up to 5 tasks per cycle
- Claims highest-priority pending task with `FOR UPDATE SKIP LOCKED`
- Spins up CrewAI agent with role matching worker_type
- Uses DeepSeek API (DEEPSEEK_API_KEY from .env)
- Writes results back to task description, marks completed

## Worker Types & Agent Personas

| worker_type | CrewAI Role | Goal | Assigns To |
|-------------|-------------|------|------------|
| developer | Infrastructure Developer | Write, test, deploy code | meghan-fixer-1 |
| fixer | System Fixer | Diagnose and fix broken systems | meghan-fixer-1 |
| monitor | System Monitor | Analyze health, produce reports | meghan-monitor-1 |
| writer | Documentation Writer | Create documentation, reports | meghan-writer-1 |
| scout | Opportunity Scout | Discover leads, opportunities | oliabo-lead |
| orchestrator | Workflow Orchestrator | Coordinate multi-step workflows | lyra |

## Key Design Decisions

- **Altair is NOT in the worker pool.** Altair is a scout/executive — spots issues, creates goals. Never assigned tasks. This was corrected Jul 28 after Brian pointed out the wrong loop.
- **Priority ordering uses CASE, not alphabetical.** `ORDER BY priority DESC` sorted 'medium' before 'critical' (alphabetical). Fixed to `CASE WHEN 'critical' THEN 1...`.
- **5 tasks per cycle, every minute** — up to 300 tasks/hour throughput. Uncapped after Brian said "burn burn burn."
- **CrewAI uses DeepSeek** via `LLM(model="deepseek/deepseek-chat")`. Free credits.

## Diagnostics

```bash
# Recent executions
psql -h localhost -U successbrian -d ecosystem_central -c "
  SELECT timestamp, status, payload->>'message' AS msg 
  FROM system_operations_log 
  WHERE subsystem = 'crewai_worker' 
  ORDER BY timestamp DESC LIMIT 10;"

# Pending executable tasks
psql -h localhost -U successbrian -d ecosystem_central -c "
  SELECT id, title, priority, worker_type, assigned_to 
  FROM tasks 
  WHERE status = 'pending' 
    AND assigned_to IS NOT NULL 
    AND worker_type = ANY(ARRAY['developer','fixer','monitor','writer','scout','orchestrator'])
  ORDER BY CASE priority WHEN 'critical' THEN 1 WHEN 'high' THEN 2 END
  LIMIT 10;"
```
