# SBOS Task Queue Patterns (Aug 30 2026)

## Two task tables — know which one you're targeting

| Table | Schema | Purpose | Active? |
|-------|--------|---------|---------|
| `public.tasks` | 14 cols: entity_type, entity_id, title, description, priority, assigned_to, worker_type, status, due_date, completed_at, created_by, created_at, updated_at | Heartbeat tasks from autonomous_huddle_executor | ZOMBIE — written but never processed |
| `successbrian_os.tasks` | 10 cols: id, assigned_to, assigned_by, title, description, priority, status, source_outbox_id, completed_at, created_at | Live task queue | ACTIVE — task_dispatcher.py reads this |

## Fix: create_tasks.py was writing to wrong table

**Problem:** `INSERT INTO tasks` without schema qualifier hits `public.tasks` (search_path order).

**Fix:** Always use schema-qualified INSERT:
```sql
INSERT INTO successbrian_os.tasks (title, description, priority, status, assigned_to, assigned_by)
VALUES (...)
```

The `successbrian_os.tasks` schema does NOT have: `entity_type`, `entity_id`, `worker_type`, `due_date`, `created_by` columns. Do not include them.

## Fix: auto_huddle.py DeepSeek 402 fallback

When DeepSeek returns HTTP 402 (balance below floor), fall back to Kilocode:

```python
def call_kilocode(system_prompt, user_prompt, max_tokens=800):
    import urllib.request
    body = {
        "model": "minimax/minimax-m2.7:free",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": 0.7
    }
    req = urllib.request.Request(
        "https://ai.kilocode.ai/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())["choices"][0]["message"]["content"]

# In call_deepseek:
except urllib.error.HTTPError as e:
    if e.code == 402:
        return call_kilocode(system_prompt, user_prompt, max_tokens)
```

## system_operations_log column name

Column for timestamps is `timestamp`, NOT `created_at`:
```sql
WHERE timestamp > NOW() - INTERVAL '1 hour'
```

## Finding zombie dispatchers

1. List all Python processes writing to task tables:
   `grep -rn "INSERT INTO.*tasks\|UPDATE.*tasks" /home/successbrian/scripts/`
2. For each writer, find the corresponding reader:
   `grep -rn "FROM.*tasks\|SELECT.*FROM.*tasks" /home/successbrian/scripts/`
3. If a table has writers but no readers in active scripts → zombie table
4. Confirm by checking recent activity: `SELECT MAX(created_at), COUNT(*) FROM schema.table GROUP BY status`
