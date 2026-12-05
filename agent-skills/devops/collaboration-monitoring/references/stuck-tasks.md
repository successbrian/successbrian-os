# Stuck Tasks Reference

## Detection Query

```sql
SELECT id, task_type, created_at, EXTRACT(EPOCH FROM (NOW() - created_at))/3600 as hours_old
FROM people.tasks 
WHERE status='in_progress' AND completed_at IS NULL
AND created_at < NOW() - INTERVAL '24 hours'
ORDER BY created_at ASC;
```

## Remediation

### Bulk Reset of Stuck Tasks
```sql
-- Reset all stuck enrichment tasks to pending
UPDATE people.tasks 
SET status='pending', assigned_to=NULL, started_at=NULL
WHERE status='in_progress' AND completed_at IS NULL AND created_at < NOW() - INTERVAL '24 hours';
```

### Targeted Reset (by type)
```sql
-- Reset only holehe_enrich stuck tasks
UPDATE people.tasks 
SET status='pending', assigned_to=NULL, started_at=NULL
WHERE task_type='holehe_enrich' AND status='in_progress' AND completed_at IS NULL AND created_at < NOW() - INTERVAL '24 hours';
```

After resetting, restart the relevant daemon or wait for next poll cycle (2 min).

## Session Findings

### 2026-06-27 Critical Finding
**17,310 stuck tasks total** - Enrichment pipeline severely degraded:
- holehe_enrich: 17,142 (primary bottleneck)
- qwen2.5_task: 60
- vera_enrich: 59
- msv_lookup: 20
- searxng_name_search: 17
- qwen3.6_task: 2

**Root cause**: The holehe_enrich queue is saturated with stuck tasks dating back to June 22-26. This blocks the entire enrichment pipeline.

## Prevention

Add stuck task count to collaboration_monitor.py bottleneck detection and report via A2A when count > 100.