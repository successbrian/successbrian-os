# Session 2026-09-08: Task Creation Works, Execution Doesn't

## Finding from Live DB Queries

| Metric | Value |
|--------|-------|
| Tasks created by altair (30 days) | 220 |
| Tasks pending in ecosystem_central.successbrian_os.tasks | 129 |
| Tasks completed in sb_os.public.tasks | **0** (410 backlog, 3 todo) |
| SBOS agent heartbeats | All from May 2026 (4+ months stale) |

## The Disconnect

**`create_tasks.py` runs correctly** (cron every 4h, caps at 100 tasks/run, 50 projects/run). It writes to `ecosystem_central.successbrian_os.tasks` (the live table).

**But execution layer is broken:**

1. **Task dispatcher** (`task_dispatcher.py`, systemd service) reads `successbrian_os.tasks` but uses CrewAI + DeepSeek:
   - CrewAI agents have **zero tools** (no terminal, no filesystem, no git)
   - DeepSeek API key went negative Sep 4 → silent failure
   - No fallback to local models (qwen2.5-coder, gemma4, etc.)

2. **SBOS worker** (`sbos_worker.py`) reads `altair.public.action_items` — different table entirely

3. **SBOS agent registry** (`sb_os.agents`) has 11 agents but **no runtime processes** — all heartbeats from May 2026

## Impact on This Skill

The task creation pipeline (this skill) works perfectly. Tasks are created, prioritized, assigned. But they land in a table that has no real executor behind it.

**The fix is not in task creation** — it's in wiring the execution layer:
- One task table (consolidate to `successbrian_os.tasks`)
- One dispatcher (replace CrewAI with `free-coding-agent` pipeline)
- Real agent processes that run terminal commands
- Local model fallback when paid APIs fail

See `sbos-orchestration/references/sbos-governance-failure-root-cause.md` for full analysis.