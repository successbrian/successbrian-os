# SBOS Goal Lifecycle — Closed-Loop Execution

Added Jul 28, 2026. The ecosystem can now go from issue detection to fix verification without human intervention.

## The Loop

```
1. DISCOVER — Pipeline Pulse detects failure, or Altair spots issue, or deliberation surfaces topic
2. GOAL — Created in ecosystem_central.public.goals (status=active, priority set)
3. PROJECT — create_tasks.py (8x/day) auto-creates project for orphan goals
4. TASK — Same cycle creates first task for active projects with no open tasks
5. ASSIGN — assign_tasks.py assigns task to worker by priority and worker_type
6. EXECUTE — crewai_worker.py (every 1min) spins up CrewAI agent, completes task
7. VERIFY — Pipeline Pulse detects recovery, or task status confirms completion
```

## Key Rules Learned Jul 28

### Altair is NOT a worker
Altair spots issues, creates goals, and hands off. Never assigned as developer/analyst/fixer. Worker maps in both `create_tasks.py` and `assign_tasks.py` were corrected:
- developer → meghan-fixer-1
- analyst → meghan-monitor-1
- Default fallback → meghan-fixer-1 (was altair)

### Goals, not ad-hoc fixes
When Altair discovers an issue (LLM endpoint down, Redis not monitored), the response is: **create a goal in SBOS**. Let the orchestrator handle it. Don't fix directly unless it's an active outage.

### Priority ordering
`ORDER BY priority DESC` is alphabetical ('medium' > 'high' > 'critical'). Always use CASE:
```sql
ORDER BY CASE priority WHEN 'critical' THEN 1 WHEN 'high' THEN 2 WHEN 'medium' THEN 3 WHEN 'low' THEN 4 END
```

### Goal sources
Goals flow from 5+ sources into one unified table:
- `altair-cli` — live session discoveries
- `deliberation_tasks` — Saturday AI Summit pending topics
- `gemini-round-N` — Gemini collaboration outputs
- `pipeline_pulse_monitor` — automated health checks
- `conversation` — direct Brian directives

## Key Tables (ecosystem_central)

```
public.goals     — 135+ active, priority-tiered
public.projects  — goal_id FK, lead_agent, status
public.tasks     — entity_type='project', entity_id, worker_type, assigned_to, status
```

## Diagnostics

```sql
-- Orphan goals (active, no project)
SELECT g.id, g.priority, g.title 
FROM goals g LEFT JOIN projects p ON p.goal_id = g.id 
WHERE g.status = 'active' AND p.id IS NULL
ORDER BY CASE g.priority WHEN 'critical' THEN 1 WHEN 'high' THEN 2 END;

-- Goal coverage summary
SELECT 
  (SELECT count(*) FROM goals WHERE status='active') AS goals,
  (SELECT count(*) FROM projects WHERE status NOT IN ('completed','cancelled')) AS projects,
  (SELECT count(*) FROM tasks WHERE status NOT IN ('completed','cancelled')) AS tasks;

-- Tasks executed by CrewAI in last hour
SELECT timestamp, payload->>'message' 
FROM system_operations_log 
WHERE subsystem='crewai_worker' AND timestamp > NOW() - INTERVAL '1 hour'
ORDER BY timestamp DESC;
```
