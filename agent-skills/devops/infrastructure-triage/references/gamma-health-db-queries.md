# Gamma Node Zero — Indirect Health Check Queries

Gamma (100.118.196.67) blocks SSH by design. We CANNOT SSH in and have never been able to.
All health checks must use indirect signals from the database and A2A hub.

## Database Tables (ecosystem_central.public)

### 1. grading_nodes — Node registration and heartbeat

```sql
-- Full inventory with staleness
SELECT node_id, node_type, status, current_load, max_concurrent,
  now() - last_heartbeat AS time_since_heartbeat,
  started_at
FROM grading_nodes ORDER BY node_id;
```

**Key signals:**
- `status = 'active'` with `last_heartbeat > 1 hour old` → **stale/frozen status** — the node died but nobody flipped the flag
- `max_concurrent` frozen at a non-zero value → node registered at init but never updated
- `current_load` stuck at a non-zero value → frozen state, not real work
- Gamma-01 default: max_concurrent=20 (high), node_type='gamma'

**Pitfall:** `status` is NEVER auto-flipped. A node can show "active" for 34+ days after dying.
Always check `now() - last_heartbeat`, not just status.

### 2. node_performance — VIEW (not table), grading metrics

```sql
-- This is a VIEW — cannot UPDATE directly
SELECT node_id, node_type, status, total_graded, avg_confidence, last_graded
FROM node_performance ORDER BY node_id;
```

**Pitfall:** `UPDATE node_performance SET status = 'offline'` fails with:
"cannot update view 'node_performance' — Views containing GROUP BY are not automatically updatable."
Only UPDATE `grading_nodes` directly.

### 3. gamma_tasks — Task queue meant for Gamma

```sql
-- Task status distribution
SELECT status, count(*), max(created_at) as latest_task, max(completed_at) as latest_completion
FROM gamma_tasks GROUP BY status ORDER BY status;

-- Recent tasks with details
SELECT id, task_type, status, priority, assigned_at, completed_at, created_at
FROM gamma_tasks ORDER BY created_at DESC LIMIT 20;

-- Self-completed tasks (never actually assigned to Gamma)
SELECT task_type, count(*) as cnt,
  count(*) FILTER (WHERE assigned_at IS NULL) as no_assign,
  count(*) FILTER (WHERE created_at = completed_at) as self_complete
FROM gamma_tasks GROUP BY task_type;

-- Actually assigned tasks (proof Gamma picked them up)
SELECT id, task_type, status, assigned_at, completed_at, created_at
FROM gamma_tasks WHERE assigned_at IS NOT NULL ORDER BY assigned_at DESC LIMIT 10;
```

**Key signals:**
- `assigned_at IS NULL` on all completed tasks → tasks were auto-resolved, Gamma never picked them up
- `created_at = completed_at` → self-closed at creation, zero processing time
- Bulk `cancelled` tasks → system gave up assigning to Gamma
- Only 1 task ever genuinely assigned = Gamma processed 1 total task in its lifetime

### 4. knowledge_bridge — Cross-node messages (ecosystem_central.altair schema)

```sql
-- Gamma-related knowledge bridge entries
SELECT id, sender, target, subject, urgency, created_at
FROM altair.knowledge_bridge
WHERE subject ILIKE '%gamma%' OR body ILIKE '%gamma%' OR sender = 'gamma-watchdog'
ORDER BY created_at DESC LIMIT 15;
```

**Key signals:**
- `gamma-watchdog` → `all` messages: self-monitoring alerts from Gamma
- Burst pattern (12+ alerts in 70 min) followed by silence → watchdog was the last process running, then died
- Complete absence of gamma-watchdog messages → Gamma's self-monitoring is dead

## A2A Hub (http://100.118.196.66:18087)

### Agents list — Check for Gamma registration

```python
import urllib.request, json
url = "http://100.118.196.66:18087/rpc"
payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "agents/list", "params": {}}).encode()
req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=15) as resp:
    result = json.loads(resp.read().decode())
    agents = result.get("result", {}).get("agents", {})
    for name, info in agents.items():
        print(f"{name}: host={info['host']}, status={info['status']}")
```

**Key signals:**
- Gamma agents should have `host` containing "gamma" or "100.118.196.67"
- Zero Gamma agents in the list = Gamma never joined the mesh
- A2A supports `agents/list` and `agents/status` (with agent_id) — other methods return -32601

## Health Assessment Matrix

When assessing Gamma, check ALL of these:

| Layer | Table/Service | Healthy Signal | Dead Signal |
|-------|--------------|----------------|-------------|
| Registration | grading_nodes | last_heartbeat < 1 hour | last_heartbeat > 24 hours |
| A2A presence | A2A agents/list | gamma agent registered on hub | no gamma agents |
| Task pickup | gamma_tasks | assigned_at IS NOT NULL on recent tasks | all tasks self-complete or cancelled |
| Self-monitoring | knowledge_bridge | gamma-watchdog sending regular messages | gamma-watchdog silent |
| Grading output | node_performance | total_graded increasing, recent last_graded | total_graded frozen, last_graded > 24 hours |

## Recovery Paths

1. **If Gamma is truly dead** (all signals negative): flip to offline in grading_nodes, redistribute capacity, clean up gamma_tasks
2. **If Gamma shows partial signals** (e.g., A2A registered but no tasks): possible partial crash, needs investigation
3. **If Gamma cannot be SSH'd**: no recovery possible without Brian's physical/console access

## Database Cleanup When Decommissioning Gamma

```sql
-- Flip to offline
UPDATE grading_nodes SET status = 'offline', max_concurrent = 0, current_load = 0 WHERE node_id = 'gamma-01';

-- Note: node_performance is a VIEW — cannot UPDATE directly. The grading_nodes update suffices.
