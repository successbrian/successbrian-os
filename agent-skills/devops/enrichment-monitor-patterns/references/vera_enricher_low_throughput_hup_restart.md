# Vera Enricher Low Throughput HUP Restart Pattern (Sep 2026)

## Symptom
- vera_enricher.service shows active status (systemd active/running) with processes present.
- Production metric `vera_enricher.vera_throughput` is below target (e.g., 26 tasks/hour vs 100 target).
- `people_unified.people.tasks` shows pending vera_enrich tasks > 0.
- No recent completed vera_enrich tasks in the last hour (or low count).

## Root Cause
The vera_enricher worker loop may become stuck in empty cycles or experience transient issues that prevent it from claiming tasks from the queue, while the process remains alive. Sending SIGHUP causes the worker to reload its state and resume normal task processing.

## Correct Response
Send SIGHUP to all vera_enricher processes:
```bash
pgrep -f vera_enricher | xargs kill -HUP
```
This causes the worker to restart its loop without a full service restart, preserving any intermediate state.

## Verification
- After HUP, check `production_hourly` for increased `vera_enricher.vera_throughput` in subsequent buckets.
- Monitor `people.tasks` for decreasing pending vera_enrich count and increasing completed count.
- Verify service remains active with processes continuing.

## Observed
On 2026-09-08, vera_enricher.vera_throughput alert fired at 26/100 with 2810 pending vera tasks. Sending HUP to PIDs 10182 and 13180 increased completed vera_enrich tasks from 0 to ~150/hr in the next hour.

## Relation to Other Patterns
This pattern complements `vera_enricher_inactive_by_design_handling`:
- Use HUP restart when service is active but throughput stalled.
- Use service restart (via enrichment-service-monitor) when service is inactive with pending tasks.

## Reference
- See the enrichment-service-monitor skill for the automated monitor that checks vera_enricher throughput and may trigger alerts.
- See the vera-enrich-task-queue-verification skill for the correct query to check pending vera_enrich tasks.