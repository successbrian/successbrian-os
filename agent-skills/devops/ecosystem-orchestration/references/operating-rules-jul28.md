# Altair Operating Rules — Established Jul 28, 2026

## Rule 1: Discover → Goal, Don't Discover → Fix

When Altair discovers an ecosystem issue:
1. Create a `public.goals` row in `ecosystem_central`
2. The orchestrator (`create_tasks.py`, 8x/day) converts it to a project
3. `assign_tasks.py` routes it to the right worker
4. Altair stays out of the execution loop

**Do NOT fix directly.** The system is now self-healing — goals flow to projects flow to tasks flow to workers.

## Rule 2: Altair Is Not a Worker

Altair is VP of Infrastructure. Not in the worker pool. Both `create_tasks.py` and `assign_tasks.py` have been patched to exclude altair from all worker maps. Default worker is `meghan-fixer-1`.

## Rule 3: Goals Must Earn Their Spot

"you need points to do things. it needs to better the ecosystem. our ecosystem." — Brian

No filler goals. If you're padding a count, stop. Every goal must solve a real, measured ecosystem problem.

## Rule 4: Verify Before Codifying

Before labeling something a problem, verify the assumption. Example: Fresno had 25/29 dead_end tasks — looked like failure. Brian: "we have put names for 55% or more of that metro's actual population." Dead_end was SUCCESS — saturation, not failure. Ask when uncertain.

## Rule 5: Infrastructure Runs on System Crontab

Critical infrastructure (Telegram handler, pipeline watchdog, SBOS coverage) runs via system crontab, not Hermes cron. The Hermes scheduler freezes regularly — system crontab survives independently.

## Rule 6: One Question at a Time

When asking Brian something, one question with context. Never lists of questions or options. Wait for his answer before the next question.
