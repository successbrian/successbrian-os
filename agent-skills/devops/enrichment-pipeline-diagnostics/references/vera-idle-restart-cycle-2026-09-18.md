# Vera Enricher Idle-Restart Cycle — Sep 18, 2026

## Context

Session: Enrichment Service Monitor run at 23:38-23:39 CDT, Sep 18 2026.

## Observations

### 23:38 CDT — Monitor run (all healthy)
- `--once` mode: 0 restarts, ~5s. All services active. No intervention needed.

### 23:39 CDT — Monitor run (1 restart)
- `--once` mode: **1 restart (vera_enricher.service)**, ~10s total.
- Detection: `Service inactive (dead/exited)`
- Action taken: `reset-failed` + `start` (already inactive path)
- Result: Active with 2 processes (PIDs 38350, 39902)
  - PID 38350: `--seed-limit 50 --batch 5 --max-queries 10 --sleep 60`
  - PID 39902: `--seed-limit 50 --batch 5 --max-queries 4 --sleep 300`

### Cycle Pattern (confirmed across multiple Sep 18 cycles)
- 23:25 → vera_enricher restarted → active with 3 processes
- 23:30 → vera_enricher restarted → active with 3 processes
- 23:35 → vera_enricher restarted → active with 2 processes
- 23:38 → all healthy (no restart)
- 23:39 → vera_enricher inactive → restarted → active with 2 processes

**Pattern**: vera_enricher starts, processes its queue, exits gracefully ("Queue exhausted"), then the monitor restarts it on the next 5-min check. This is normal idle-restart cycling, NOT crash-looping.

### Distinction Criteria
**NOT crash-looping** when:
1. Restart succeeds (service becomes active)
2. Processes spawn and are running
3. Service processes work and exits on its own
4. Cycle repeats predictably every 5 minutes

**Escalate** when:
- 3× consecutive failed restarts
- 0 processes after restart
- No task processing after restart within reasonable window

## Log Excerpts

```
2026-09-18 23:39:26,543 - INFO - Enrichment Service Monitor starting up (one-shot mode)
2026-09-18 23:39:26,575 - INFO - Service vera_enricher.service needs restart: Service inactive (dead/exited) — restarting to process future tasks
2026-09-18 23:39:26,575 - INFO - Attempting to restart vera_enricher.service
2026-09-18 23:39:26,580 - INFO - vera_enricher.service already inactive — resetting failed state and starting
2026-09-18 23:39:29,635 - INFO - Successfully restarted vera_enricher.service
2026-09-18 23:39:31,689 - INFO - Service vera_enricher.service is active with 2 processes after restart
2026-09-18 23:39:36,620 - INFO - Enrichment service monitor check completed
```

## Cross-Reference
- See `enrichment-health-patterns` skill for idle-by-design diagnostic patterns and Vera Enricher Service Specifics.
- Second brain entry: "Enrichment Service Monitor cycle 2026-09-18 23:39" (verified, tags: enrichment, monitor, vera_enricher, cycle).