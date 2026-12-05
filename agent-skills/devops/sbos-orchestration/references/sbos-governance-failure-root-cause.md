# SBOS Governance Failure Root Cause — Sep 8, 2026

**Session finding:** SBOS governance stopped because the execution layer was never wired to the planning layer.

## The Three Task Tables Problem

| System | Database | Table | Reader | Status |
|--------|----------|-------|--------|--------|
| SBOS (planning) | `sb_os` | `public.tasks` | `create_tasks.py`, `assign_tasks.py` (DEAD) | 410 backlog, 3 todo — **no executor** |
| SBOS Worker | `altair` | `public.action_items` | `sbos_worker.py` (cron, flock-locked) | PARTIAL — only processes action_items |
| Task Dispatcher | `ecosystem_central` | `successbrian_os.tasks` | `task_dispatcher.py` (systemd service) | PARTIAL — CrewAI + DeepSeek, fails silently when key blocked |

**Project harness writes to `ecosystem_central.tasks` (SBOS) — neither dispatcher sees these.**

## Why Agents Don't Execute

1. **SBOS agents are DB rows only** — 11 agents in `sb_os.agents` (daily-assigner, goal-analyzer, meghan-alpha, etc.) have `last_heartbeat` from **May 2026**. No runtime process claims their tasks. The "agents" table is a registry, not a runtime.

2. **DeepSeek dependency is the execution engine** — `task_dispatcher.py` spins CrewAI agents using DeepSeek API. When DeepSeek balance went negative (Sep 4), **execution silently failed** and tasks stayed pending. No fallback to local models.

3. **CrewAI agents have ZERO tools** — No terminal, no filesystem, no DB, no git. They are TEXT-IN-TEXT-OUT only. The agent receives task as text, generates text claiming what it did, dispatcher marks `done` based on SELF-REPORT. Zero verification. Zero file creation. Zero code execution.

## Evidence of Zero Execution

- 220 altair-created tasks in ecosystem_central in 30 days → 129 still pending
- Ones marked "done" in `action_items` are LLM-generated *analysis*, not infrastructure execution
- No tasks ever moved to `done` in `sb_os.public.tasks` (410 backlog, 3 todo, zero done ever)

## The Fix (not more planning)

Wire **one** task table → **one** dispatcher → **real agent processes** that can run terminal commands, not just LLM analysis.

Key insight from user: "execute the tasks" was asked many times. The answer: three disjoint task tables, two half-working dispatchers, zero agent runtimes for the SBOS agent registry.