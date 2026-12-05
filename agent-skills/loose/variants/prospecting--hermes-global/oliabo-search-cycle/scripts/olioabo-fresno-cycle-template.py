## Jul 20, 2026 Cycle Script (Verified Working)

```python
#!/usr/bin/env python3
import json
import subprocess
from urllib.request import Request, urlopen
from datetime import datetime

HUB = "http://100.118.196.66:18087"
AGENT = "oliao-fresno"

def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

def query_db(sql):
    cmd = ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-c", sql]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return result.stdout.strip() if result.returncode == 0 else None
    except:
        return None

def main():
    rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    poll = rpc("message/poll", {"agent_id": AGENT})
    msgs = poll.get("result", []) if isinstance(poll.get("result", []), list) else poll.get("result", {}).get("messages", [])
    
    report = {
        "cycle_ts": int(datetime.utcnow().timestamp()),
        "agent": AGENT,
        "messages_found": len(msgs),
        "pipeline_total": int(query_db("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';") or 0),
    }
    rpc("message/send", {"to": "meghan-alpha", "content": json.dumps(report)})
    print(json.dumps(report, indent=2))
```

## Key Patterns Applied
1. Agent ID: `oliao-fresno` (note: different from profile name `oliabo-chicago`)
2. Null score check: `lead_score IS NULL` only (no empty string check - smallint type)
3. Report format: `{"to": "...", "content": json_report}` (top-level params)