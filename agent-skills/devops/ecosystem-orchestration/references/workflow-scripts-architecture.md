# Workflow Scripts Architecture

**Established Jul 26, 2026.** The project manager agent uses 4 specialized workflow scripts, each with LLM support, called by the orchestrator (`project_manager.py`).

## Scripts

| Script | Path | Purpose |
|--------|------|---------|
| `qa_tasks.py` | `/home/successbrian/scripts/financial/qa_tasks.py` | QA completed tasks for quality |
| `create_tasks.py` | `/home/successbrian/scripts/financial/create_tasks.py` | Create tasks from goals/projects |
| `assign_tasks.py` | `/home/successbrian/scripts/financial/assign_tasks.py` | Assign pending tasks by priority |
| `investigate_blockers.py` | `/home/successbrian/scripts/financial/investigate_blockers.py` | Detect blockers, create research + performance tasks |
| `project_manager.py` | `/home/successbrian/scripts/financial/project_manager.py` | Orchestrator — calls all 4 in sequence |

## LLM Integration

All scripts use LiteLLM at `http://127.0.0.1:4000` with the local `llama3.1` model. Every script has a **heuristic fallback** when the LLM is unavailable, so nothing breaks.

## Systemd Services

| Service | Purpose |
|---------|---------|
| `project-manager.service` | Orchestrator (calls all 4 scripts) |
| `qa-tasks.service` | QA workflow standalone |
| `create-tasks.service` | Task creation standalone |
| `assign-tasks.service` | Task assignment standalone |
| `investigate-blockers.service` | Blocker investigation standalone |

All services are oneshot, enabled, and run as `successbrian` user.

## Schedule

Cron: `0 3,7,9,11,13,15,19,23 * * *` (8x/day, every 4 hours)

## Key Patterns

### Heuristic Fallback

When the LLM is unavailable (timeout, error, non-JSON response), each script falls back to a heuristic approach:
- `qa_tasks.py`: Checks description length, duration, priority-worker alignment
- `create_tasks.py`: Uses priority-based task generation with default worker assignments
- `assign_tasks.py`: Uses priority-based worker mapping with load balancing
- `investigate_blockers.py`: Uses age thresholds to create research + performance tasks

### Outbox Delivery

Every script pushes a summary to `successbrian_os.outbox` with:
- `source_agent`: script name (e.g., "qa_tasks", "create_tasks")
- `message_type`: report type (e.g., "qa_report", "task_creation_report")
- `target_agent`: "altair"
- `subject`: descriptive subject line
- `body`: formatted report with key metrics
- `priority`: "normal"

### Logging

All scripts log to `system_operations_log` in PostgreSQL:
- `subsystem`: script name (e.g., "qa_tasks", "create_tasks")
- `action_type`: "cycle"
- `status`: "ok", "warn", or "error"
- `payload`: JSON with message and key metrics