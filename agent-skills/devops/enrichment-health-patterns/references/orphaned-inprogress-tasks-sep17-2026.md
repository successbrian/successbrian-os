# Orphaned In-Progress Tasks — Sep 17, 2026

## Incident

`enrichment_service_monitor.py --once` at 21:00:34 CDT ran clean: 0 restarts, ~5s, exit 0. All 45+ monitored services active. Vera_enricher correctly left inactive by design (0 pending `vera_enrich` tasks confirmed via direct psql in 103ms using `idx_vera_enrich_claim_opt`).

However, 11 `vera_enrich` tasks were stuck `in_progress` status since the worker's last cycle at 17:12 CDT (3h 48min prior). The worker had exited gracefully with "Queue exhausted after 16 cycles, 13 total enriched" and exit code 0 (SUCCESS).

## Root Cause

The monitor's `get_pending_tasks_for_service` function queries:
```sql
SELECT COUNT(*) FROM people.tasks 
WHERE task_type IN ('vera_enrich') 
  AND status = 'pending' 
  AND (assigned_to IS NULL OR assigned_to = '') 
  AND (worker_id IS NULL OR worker_id = '');
```

This correctly checks `pending` only. Tasks stuck in `in_progress` are invisible. The worker exited between task completion and status write-back, leaving tasks stranded.

## Detection

```sql
SELECT COUNT(*) FROM people.tasks WHERE task_type = 'vera_enrich' AND status = 'in_progress';
```
If >0 while vera_enricher is inactive → orphaned. Monitor will NOT flag this.

## Resolution

Not auto-resolved as of this report. These tasks will eventually time out and re-queue, but timeline is unknown. Options:
1. Manual status reset: `UPDATE people.tasks SET status='pending', worker_id=NULL, assigned_to=NULL WHERE id IN (SELECT id FROM people.tasks WHERE task_type='vera_enrich' AND status='in_progress')`
2. Restart vera_enricher to reclaim in_progress tasks (risky if it creates duplicate processing)
3. Fix worker write-back phase to be atomic: mark task done BEFORE exiting

## Lessons

- Monitor task-query gap: `status='pending'` only catches unclaimed work, not work-in-flight
- Graceful worker exit ≠ all tasks completed — race condition between fetch and write-back
- Consider adding a `completed_at`-based staleness check: tasks in_progress for >N hours with no worker activity → orphaned
- Cross-reference: `enrichment-pipeline-diagnostics` skill has worker health audit pattern (compare processes to DB completions)