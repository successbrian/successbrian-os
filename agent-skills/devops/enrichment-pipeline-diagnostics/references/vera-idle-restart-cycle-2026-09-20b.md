# Vera Enricher Idle-Restart Cycle — Sep 20 05:14 CDT

## Observation

During a scheduled enrichment service monitor run at **Sep 20 05:13:49**, all 56 monitored services reported healthy. The monitor completed in ~13 seconds with zero restarts.

However, **vera_enricher exited gracefully at 05:14:02** (13 seconds after the check completed), logging:
- "Queue exhausted after 5 cycles, exiting gracefully"
- "Vera Enricher v2 — Finished after 5 cycles, 0 total enriched"

Vera_enricher was restarted manually at ~05:15 after being found inactive.

## Root Cause

Vera_enricher follows a deterministic lifecycle:
1. Starts on restart
2. Runs up to 5 cycles checking for pending `vera_enrich` tasks
3. Each cycle finds 0 pending tasks (queue confirmed empty: 598,789 completed, 95,722 cancelled, 13,992 not_found, 0 pending)
4. After 5 empty cycles, exits gracefully with "Queue exhausted"
5. Enrichment Service Monitor (5-min timer) restarts it again -> cycle repeats

## The "False Clean" Timing Gap

The monitor checks service health via `systemctl is-active`. At check time, a service that was restarted minutes ago may still appear active — but if it runs 5 empty cycles and exits gracefully, it goes inactive within seconds after the check completes. This creates a **false clean** reading.

**Implication**: A single monitor snapshot at one timestamp does not guarantee stability over the next several seconds. For vera_enricher specifically, the window between "active at check time" and "inactive after graceful exit" is approximately 13 seconds (5 cycles x ~2s each + exit).

## DB State at Time of Check

- Pending `vera_enrich` tasks: 0
- Total `vera_enrich` tasks: ~667,800 (completed + cancelled + not_found + done)
- No task backlog; service had nothing to process

## Related

- Pattern first observed: Sep 18 (see references/vera-idle-restart-cycle-2026-09-18.md)
- Same pattern confirmed Sep 19 (references/vera-idle-restart-cycle-2026-09-19.md) and early Sep 20 (references/vera-idle-restart-cycle-2026-09-20.md)
- Monitor script: /home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py
