# Two Task Tables — The Disconnect

## Problem Discovered Aug 11, 2026

The SBOS system has TWO separate task tables:

| Table | Used By | Status |
|-------|---------|--------|
| `public.tasks` | create_tasks.py, assign_tasks.py | **Both services DEAD** |
| `successbrian_os.tasks` | task-dispatcher.service | **ALIVE** — 456 done |

## Key Differences

- `public.tasks` uses `worker_type` + `entity_type`/`entity_id` for project linking
- `successbrian_os.tasks` uses `assigned_to` (agent name) — no project linking
- task-dispatcher queries `WHERE status='pending'` but tasks created as 'backlog' never get picked up
- create_tasks.py and assign_tasks.py both dead — SBOS orchestration broken

## Dispatcher Reality Check

CrewAI text-only agents. CANNOT write files or run code. Produce text summaries only. For real code: replace with qwen2.5-coder:32b pipeline or Claude Code/OpenCode.
