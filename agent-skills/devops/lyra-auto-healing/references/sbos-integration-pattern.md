# SBOS Integration Pattern — Reusable for Any Agent

## 6 Touchpoints for Full SBOS Integration

### 1. Agent Registration
```sql
INSERT INTO successbrian_os.agents 
  (agent_name, display_name, role, status, heartbeat_frequency, 
   python_daemon, systemd_service, description, dependencies, tags, metadata, last_seen)
VALUES (...);
```

### 2. Structured Logging (NO DISK FILES)
```python
SELECT successbrian_os.write_log(
    'agent_name', 'info', 'component', 'message', NULL
);
```
Never write to `.log` files. Brian hates log files.

### 3. Outbox Writing
```python
INSERT INTO successbrian_os.outbox 
  (source_agent, message_type, target_agent, subject, body, priority)
VALUES ('agent_name', 'finding', 'altair', 'subject', 'body', 'normal');
```

### 4. Heartbeat
```python
UPDATE successbrian_os.agents 
SET last_seen = NOW(), updated_at = NOW()
WHERE agent_name = 'agent_name';
```

### 5. Task Consumption
Read from `successbrian_os.tasks` (not `public.tasks`):
```sql
SELECT * FROM successbrian_os.tasks 
WHERE assigned_to = 'agent_name' AND status IN ('pending', 'in_progress');
```

### 6. Signal Emission
Write operational signals to outbox with `message_type='signal'` for cross-agent awareness.

## Common Pitfalls

### NULL vs 'NULL' in SQL
```python
# WRONG
sql = f"'{'NULL'}'"  # String 'NULL', not SQL NULL — fails on jsonb params

# RIGHT
details_sql = "NULL"  # unquoted SQL NULL
# Or with jsonb: f"'{json_str}'::jsonb"
```

### Urgency Constraint
`successbrian_os.outbox` urgency and `altair.knowledge_bridge` urgency both have CHECK constraints. Verify valid values before inserting.

### pg_query() Silent Failures
The common pattern `subprocess.run(["psql", ...], capture_output=True)` returns empty stdout on error with no exception. Always check `returncode != 0` or add a raise.

### Import Path
For agents running from different directories, add the pipeline path:
```python
import sys
sys.path.insert(0, "/home/unified_people_pipeline/pipeline")
```
