# Harness Diagnostic Queries

All queries target **ecosystem_central** database unless noted.
Connection: `psql -h /var/run/postgresql -p 5432 -U successbrian -d ecosystem_central`

## SBOS Health Gate

Stale critical tasks blocking SBOS health (>48h pending/in_progress):

```sql
SELECT id, title, status, priority, created_at
FROM tasks
WHERE priority = 'critical'
  AND status IN ('pending', 'in_progress')
  AND created_at < NOW() - INTERVAL '48 hours'
ORDER BY created_at ASC;

SELECT COUNT(*) AS stale_critical
FROM tasks
WHERE priority = 'critical'
  AND status IN ('pending', 'in_progress')
  AND created_at < NOW() - INTERVAL '48 hours';
```

## Planning Project Pipeline

Projects in planning stage:

```sql
SELECT p.id, p.title, p.status, p.priority,
       g.title as goal_title, p.created_at
FROM projects p
JOIN goals g ON g.id = p.goal_id
WHERE p.status = 'planning'
  AND g.status = 'active'
ORDER BY
    CASE p.priority
        WHEN 'critical' THEN 1 WHEN 'high' THEN 2
        WHEN 'medium' THEN 3 ELSE 4 END,
    p.created_at DESC;
```

Project status distribution (detect pipeline gaps):

```sql
SELECT status, count(*) FROM projects GROUP BY status ORDER BY status;
```

## Gate Status

All gates with pass/fail:

```sql
SELECT gate_key, gate_name, gate_type, threshold, current_value, unit, status
FROM money_flow_gates
ORDER BY status, gate_key;
```

Passed gates only:

```sql
SELECT gate_key, gate_name, current_value, threshold,
       round(100 * current_value / threshold, 1) as pct
FROM money_flow_gates
WHERE status = 'passed';
```

## Stalled Projects

Planning projects with no tasks in 7 days:

```sql
SELECT p.id, p.title, p.priority, p.goal_id,
       MAX(t.created_at) as last_task
FROM projects p
LEFT JOIN goals g ON g.id = p.goal_id
LEFT JOIN tasks t ON t.created_by = 'altair'
                 AND t.created_at > NOW() - INTERVAL '7 days'
WHERE p.status = 'planning'
  AND (g.status = 'active' OR g.status IS NULL)
GROUP BY p.id, p.title, p.priority, p.goal_id
HAVING MAX(t.created_at) IS NULL
   OR MAX(t.created_at) < NOW() - INTERVAL '7 days';
```

## AnythingLLM Push Troubleshooting

DB file size check (filesystem, not SQL):

```bash
ls -la /home/successbrian/anything-llm/storage/anythingllm.db
```

If 0 bytes → DB uninitialized, workspace_documents table missing, push fails silently.

DB tables (if DB exists):

```bash
sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db ".tables"
sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db "SELECT name FROM sqlite_master WHERE type='table';"
```
