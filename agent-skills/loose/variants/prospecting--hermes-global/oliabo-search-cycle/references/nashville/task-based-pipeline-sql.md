# Task-Based Pipeline SQL — Correct Queries

## Background
The `people.people` table does NOT have `msv_status` or `qwen_status` columns. Attempting `SELECT ... WHERE msv_status = 'done'` or `WHERE qwen_status = 'done'` on `people.people` produces:

```
ERROR: column "msv_status" does not exist
ERROR: column "qwen_status" does not exist
```

All MSV and qwen enrichment state is tracked in `people.tasks` with `task_type` values:
- `msv_lookup` — MSV enrichment
- `qwen3.6_task` — qwen3.6 enrichment
- `qwen2.5_task` — qwen2.5 enrichment

Status values: `done`, `pending`, `in_progress`, `completed`, `failed`, `cancelled`.

## Correct Queries

### MSV counts
```sql
SELECT 
  COUNT(*) FILTER (WHERE t.task_type = 'msv_lookup' AND t.status = 'done') as msv_done,
  COUNT(*) FILTER (WHERE t.task_type = 'msv_lookup' AND t.status = 'pending') as msv_pending,
  COUNT(*) FILTER (WHERE t.task_type = 'msv_lookup' AND t.status = 'in_progress') as msv_in_progress,
  COUNT(*) FILTER (WHERE t.task_type = 'msv_lookup' AND t.status = 'completed') as msv_completed,
  COUNT(*) FILTER (WHERE t.task_type = 'msv_lookup' AND t.status = 'failed') as msv_failed
FROM people.tasks t
JOIN people.pipelines pl ON pl.person_id = t.person_id
WHERE pl.pipeline = 'oliabo_nashville';
```

### Qwen enrichment counts
```sql
SELECT 
  COUNT(*) FILTER (WHERE t.task_type = 'qwen3.6_task' AND t.status = 'done') as qwen36_done,
  COUNT(*) FILTER (WHERE t.task_type = 'qwen3.6_task' AND t.status = 'pending') as qwen36_pending,
  COUNT(*) FILTER (WHERE t.task_type = 'qwen3.6_task' AND t.status = 'failed') as qwen36_failed,
  COUNT(*) FILTER (WHERE t.task_type = 'qwen3.6_task' AND t.status = 'cancelled') as qwen36_cancelled,
  COUNT(*) FILTER (WHERE t.task_type = 'qwen2.5_task' AND t.status = 'done') as qwen25_done,
  COUNT(*) FILTER (WHERE t.task_type = 'qwen2.5_task' AND t.status = 'pending') as qwen25_pending,
  COUNT(*) FILTER (WHERE t.task_type = 'qwen2.5_task' AND t.status = 'failed') as qwen25_failed,
  COUNT(*) FILTER (WHERE t.task_type = 'qwen2.5_task' AND t.status = 'cancelled') as qwen25_cancelled
FROM people.tasks t
JOIN people.pipelines pl ON pl.person_id = t.person_id
WHERE pl.pipeline = 'oliabo_nashville';
```

### Quick unified pipeline health check
```sql
SELECT json_agg(json_build_object('type', t.task_type, 'status', t.status, 'count', cnt))
FROM (
  SELECT t.task_type, t.status, COUNT(*) as cnt
  FROM people.tasks t
  JOIN people.pipelines pl ON pl.person_id = t.person_id
  WHERE pl.pipeline = 'oliabo_nashville'
  GROUP BY t.task_type, t.status
  ORDER BY cnt DESC
) t;
```
