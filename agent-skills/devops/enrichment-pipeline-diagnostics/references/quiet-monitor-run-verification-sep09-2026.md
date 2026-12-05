# Quiet Monitor Run Verification — 2026-09-09

A one-shot enrichment monitor run completed with exit code 0 and only generic start/completion log lines. A separate live verification found:

- `enrichment-service-monitor.timer`: active and enabled.
- All monitored enrichment units: active.
- `vera_enricher.service`: active with a real main PID and recent completed enrichment cycles.
- Exact `people.tasks` query: roughly 900 pending `vera_enrich` tasks; a 60-second repeat showed no count change.

## Durable lesson

Exit code 0 from the monitor proves only that the check cycle finished. It does not prove that every service is healthy or that a large queue is moving. For quiet runs, verify the timer, unit states, main PIDs, recent worker journal output, and a short queue-movement sample before deciding whether to report or remain silent.

Use the exact task type `vera_enrich`; do not add the non-existent `vera` type to a query against the large `people.tasks` table. Prefer `systemctl show --property=MainPID,ActiveState,SubState,NRestarts` over broad `pgrep -f` counts, which can include unrelated processes.

Classify a Vera backlog as:

- healthy: active worker, recent completed cycles, and pending count decreasing;
- possible stall: active worker with no recent completed cycle or no queue movement during an observation window;
- restart candidate: inactive with pending work, active with no main process, crash-loop state, or failed restart attempts.

Do not restart solely because the queue is large. Report a quiet run as `[SILENT]` only when there is no new actionable delta; if a stall is newly confirmed, report service state, pending count/delta, last successful cycle, and the next action.
