# Vera Enricher Task Query

To determine if the Vera enrichment worker has work to do, query the `people.tasks` table for pending and recently completed `vera_enrich` tasks.

## Pending Vera Tasks
```sql
SELECT count(*) 
FROM people.tasks 
WHERE status = 'pending' 
  AND task_type = 'vera_enrich';
```

## Completed Vera Tasks (last hour)
```sql
SELECT count(*) 
FROM people.tasks 
WHERE status = 'completed' 
  AND task_type = 'vera_enrich' 
  AND completed_at > NOW() - INTERVAL '1 hour';
```

## Interpretation
- If `pending > 0`, the worker has work and should be running.
- If `pending = 0` and `completed_1h = 0`, the worker is idle and may have exited gracefully (expected after 5 empty cycles).
- If `pending = 0` but `completed_1h > 0`, the worker recently completed work and may be idle waiting for more tasks.

See also: `references/sep01-vera-restart-permission-dedup.md` for restart procedures.