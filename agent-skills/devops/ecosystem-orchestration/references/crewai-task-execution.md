# CrewAI Task Execution Layer

**Established Jul 28, 2026.** The final piece of the SBOS goal→project→task→execution loop. Previously, tasks were created and assigned to worker names in the database, but nothing actually executed them. The CrewAI dispatcher bridges that gap.

## Architecture

```
public.tasks (pending, assigned_to=meghan-fixer-1)
  → crewai_worker.py (cron, every 2 min)
    → claims one task (FOR UPDATE SKIP LOCKED)
      → spins up CrewAI agent matching worker_type
        → executes with DeepSeek LLM
          → writes result back to task.description
            → marks task completed
```

## Script Location

`/home/successbrian/scripts/financial/crewai_worker.py`

## Crontab

```
*/2 * * * * export $(grep -v '^#' /home/successbrian/.hermes/.env | xargs) && /usr/bin/python3 /home/successbrian/scripts/financial/crewai_worker.py >> /tmp/crewai_worker.log 2>&1
```

## Worker Type → CrewAI Agent Mapping

| DB worker_type | CrewAI Role | Goal | Backstory |
|----------------|-------------|------|-----------|
| developer | Infrastructure Developer | Write, test, deploy code | Senior dev on K11 Alpha, terminal+filesystem+DB access |
| fixer | System Fixer | Diagnose and fix broken systems | First responder, checks logs, tests connectivity, surgical fixes |
| monitor | System Monitor | Analyze health, produce actionable reports | Pipeline health, resource usage, agent connectivity |
| writer | Documentation Writer | Create clear docs, reports, content | Makes complex systems understandable, concrete examples |
| scout | Opportunity Scout | Discover leads, opportunities, patterns | Web search, data analysis, pattern recognition |
| orchestrator | Workflow Orchestrator | Coordinate multi-step workflows | Dependencies, critical path, throughput optimization |

## LLM Configuration

Uses DeepSeek (`deepseek/deepseek-chat`) with API key from environment (`DEEPSEEK_API_KEY`). Falls back gracefully if key is missing — CrewAI will use its default.

## Execution Flow

1. `claim_next_task()` — picks highest-priority pending task with executable worker_type, uses `FOR UPDATE SKIP LOCKED` to prevent double-claiming
2. `execute_with_crewai()` — creates Agent + Task + Crew, calls `crew.kickoff()`
3. `complete_task()` — updates task status to 'completed', appends result to description
4. One task per cycle (every 2 min) to keep costs predictable
5. Results logged to `system_operations_log` (subsystem='crewai_worker')

## Executable Worker Types

Only these worker_types are picked up for CrewAI execution:
- developer, fixer, monitor, writer, scout, orchestrator

Tasks with worker_type 'analyst' or unset are skipped (they need human review or different handling).

## Result Handling

Results are appended to `tasks.description` with a timestamp marker:
```
--- CrewAI Result (2026-07-28T22:49:20Z) ---
[agent output here]
```

## Pitfalls

- **LLM endpoint down (port 4000):** If LiteLLM is down, CrewAI will fail. Currently uses DeepSeek API directly via `LLM(model="deepseek/deepseek-chat")` — not dependent on local LiteLLM.
- **CrewAI import timeout:** `import crewai` can be slow (5-10s). The 2-minute cron interval plus 130s timeout provides enough headroom.
- **Single task per cycle:** By design. Don't increase without understanding cost implications. Each task costs one LLM call plus agent tool usage.
- **Altair is NOT in the worker pool:** Tasks assigned to 'altair' (from before Jul 28 fix) won't be picked up. Reassign them or let assign_tasks.py fix them on next cycle.
