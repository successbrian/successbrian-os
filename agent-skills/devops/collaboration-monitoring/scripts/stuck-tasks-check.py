# Stuck Tasks Detection Script

This script can be run standalone or sourced by collaboration_monitor.py.

```bash
# Run directly
python3 /home/successbrian/.hermes/profiles/altair/skills/devops/collaboration-monitoring/references/stuck-tasks-check.py
```

```sql
-- Get stuck task count
SELECT COUNT(*) FROM people.tasks WHERE status='in_progress' AND completed_at IS NULL AND created_at < NOW() - INTERVAL '24 hours';

-- Get breakdown by type
SELECT task_type, COUNT(*) FROM people.tasks WHERE status='in_progress' AND completed_at IS NULL AND created_at < NOW() - INTERVAL '24 hours' GROUP BY task_type ORDER BY count DESC;
```