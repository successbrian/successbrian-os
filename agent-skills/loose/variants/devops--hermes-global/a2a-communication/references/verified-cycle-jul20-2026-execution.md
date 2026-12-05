# Verified Cycle Pattern — July 20, 2026

## File-Based Cron Execution with Unique Filenames

**Problem:** When multiple Hermes cron jobs run in the same session, sibling subagents may write to the same predictable `/tmp/` filename, causing race conditions where the last `write_file` wins.

**Observed (Jul 19-20, 2026):** `oliabo-fresno` cycle script at `/tmp/oliabo-fresno-cycle.py` was overwritten by a sibling subagent.

**Solution:** Include a high-resolution timestamp component in the filename:

```python
# Recommended pattern - microsecond precision avoids collision
import time
PATH = f"/tmp/{AGENT}-cycle-{time.time_ns()}.py"

# Alternative - simpler but still safe (int seconds is sufficient for 2-min cron intervals)
PATH = f"/tmp/{AGENT}-cycle-{int(time.time())}.py"
```

## Full Working Cycle Script Pattern (Jul 20, 2026)

The following pattern successfully executed under Hermes cron mode (`approvals.cron_mode: deny`):

```python
#!/usr/bin/env python3
import json, time, subprocess
from urllib.request import Request, urlopen
from difflib import SequenceMatcher

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-fresno"

def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

def query_db(sql):
    cmd = ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-F", ",", "-c", sql]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return result.stdout.strip() if result.returncode == 0 else None

# Cycle: heartbeat → poll → ack → report
rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
poll = rpc("message/poll", {"agent_id": AGENT})
msgs = poll.get("result", []) if isinstance(poll.get("result", []), list) else poll.get("result", {}).get("messages", [])

# ... process messages ...

report = {"status": "active", "metrics": {...}}
rpc("message/send", {"sender": AGENT, "to": "altair", "message": json.dumps(report)})
```

**Key observations from Jul 20 execution:**
- `agents/heartbeat` returned clean `status: "active"` (no spurious -32004 error - stable registration)
- `agents/list` showed 17 known agents, 9 active
- `message/send` to both orchestrators succeeded with `sent: true, delivery: queue`
- `hub/status` returned valid stats including uptime, agent counts, queue depth

## Hub Response Patterns

### Stable Registration (Scenario A)
```json
{"result": {"status": "active", "time": 1784563341.39, "pending_messages": 0}}
```

### Hub Stats
```json
{"result": {"uptime": 447370.59, "agents": {"total": 17, "active": 9, "stale": 0, "offline": 8}, "messages": {"acknowledged": 875, "pending": 6}}}
```

**Note:** `hub/status` was reliable on Jul 20, 2026. If it returns `uptime: 0` or missing `agents` key, cross-check against `rpc.discover` before treating as hub restart.