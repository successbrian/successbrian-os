# Dual-Hub Failure — Sep 17, 2026

## Scenario

Both A2A hubs simultaneously unreachable from K11 Alpha:
- **Local hub** (127.0.0.1:18087): Healthy (status:ok, uptime 1289692s) but **0 agents registered**. `agents/list` returns `{"agents": {}}`. `message/send` returns `sent:true, delivery:"queue"` but messages are stranded — no recipients to deliver to.
- **Node Zero** (100.118.196.66:18087): Connection refused. `rpc.discover` times out. All JSON-RPC methods unreachable.

## Pre-Huddle Ping Results (Thu Sep 17 21:00 CT)

| Agent | Local Hub | Node Zero | KB Target | Status |
|-------|-----------|-----------|-----------|--------|
| oliabo-lead | sent:true, stranded | UNREACHABLE | target='oliabo-lead' | NO RESPONSE |
| meghan-alpha | sent:true, stranded | UNREACHABLE | target='meghan-alpha' | NO CONFIRMED |

## Escalation Chain Used

1. A2A → both hubs dead (messages accepted but stranded)
2. KB individual-target pings written for oliabo-lead (id=1436) and meghan-alpha (id=1437)
3. KB broadcast to all (id=1439) for Brian visibility
4. Second_brain entry written (id=368)

## Key Insight

The escalation target when oliabo-lead doesn't respond (meghan-alpha per protocol) was ALSO unreachable via A2A. This creates an escalation dead-end. KB individual-target pings are the last reliable delivery mechanism when A2A is fully degraded.

## Detection Script

```python
import urllib.request, json, time

def probe_hubs():
    results = {}
    for name, url in [("local", "http://127.0.0.1:18087"),
                       ("node-zero", "http://100.118.196.66:18087")]:
        try:
            body = json.dumps({"jsonrpc":"2.0","method":"rpc.discover","id":int(time.time()*1000)}).encode()
            req = urllib.request.Request(url, data=body, headers={"Content-Type":"application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=5) as resp:
                r = json.loads(resp.read().decode())
                agents = r.get("result", {}).get("agents_known", [])
                results[name] = {"status": "ok", "agents": agents}
        except Exception as e:
            results[name] = {"status": "error", "error": str(e)}
    return results
```

## Resolution

- Primary: Restart/have Brian restart the unreachable hub (systemd)
- Immediate: KB INSERT to specific agent targets
- Verification: `SELECT * FROM knowledge_bridge WHERE target='<agent>' ORDER BY created_at DESC LIMIT 1`