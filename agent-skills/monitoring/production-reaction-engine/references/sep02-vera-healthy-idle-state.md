# Vera Enricher Healthy-Idle State Detection (Sep 2 2026)

## Problem
The `vera_enricher.vera_throughput` metric showed 0.0 (target: 100.0), triggering an unnecessary worker restart. The reaction engine sent HUP to PID 23633, causing the worker to terminate.

## Analysis
Upon investigation, found:
- Process was running (PID 23633) but **0 pending tasks** in queue
- Per skill guidance: **Do not restart** when process is alive + pending = 0 (healthy-idle state)
- Restarting an idle worker changes nothing and accumulates duplicate processes across cron cycles

## Correct Detection Procedure
To distinguish true idle vs stuck process for vera_enricher:

1. **Check process existence**: `ps aux | grep vera_enricher`
2. **Check pending tasks**: `SELECT count(*) FROM people.tasks WHERE task_type='vera_enrich' AND status='pending'`
3. **If pending = 0 and process alive → worker is healthy idle. DO NOT restart.**
4. **Only restart if process is missing AND pending > 0.**

## What Happened in Session
Despite the correct procedure being documented in the skill, the reaction engine's `restart_vera_worker()` function only checked process existence, not queue depth. It sent HUP to PID 23633 when:
- `ps aux | grep vera_enricher` showed process running
- `SELECT count(*) FROM people.tasks WHERE task_type='vera_enrich' AND status='pending'` returned 0
- Despite zero vera throughput, other enrichment paths were working (showed 3,648 emails added via other paths in last day)

## Result
- Process respawned (new PID 8137) but throughput remained 0 as no work was queued
- Systemd service `vera_enricher.service` automatically detected termination and auto-restarted worker within 25 seconds
- **Verification**: Service now `active (running)` – self-healing mechanisms working correctly

## Lesson Learned
Always verify queue depth before restarting vera workers; zero throughput with healthy process and empty queue indicates healthy-idle state, not failure.

## Related Files
- `/home/successbrian/.hermes/scripts/production_reactions.py` (specifically the `restart_vera_worker()` function)
- People tasks table: `people.tasks`