# A2A Hub Format Fixes

## The `from` Parameter (Aug 10, 2026 Discovery)

The Oliabo A2A hub at `http://100.118.196.66:18087` requires a top-level `"from"` parameter in `message/send` calls.

### Error Message
```
{"jsonrpc":"2.0","id":1,"error":{"code":-32001,"message":"from (agentId) required"}}
```

### Working Formats

| Format | Status | Notes |
|--------|--------|-------|
| `{"from": "agent-name", "to": "target", "message": "..."}` | ✅ WORKS | Single string message |
| `{"from": "agent-name", "to": "target", "message": json.dumps(report)}` | ✅ WORKS | JSON-stringified report |

### Broken Formats

| Format | Status | Notes |
|--------|--------|-------|
| `{"sender": "agent-name", ...}` | ❌ FAILS | Returns "from (agentId) required" |
| `{"from": "agent-name", "content": "..."}` | ❌ FAILS | Returns "from (agentId) required" |
| `{"from": "agent-name", "to": "target", "payload": {"message": "..."}}` | ❌ FAILS | Returns "from (agentId) required" |

### Verified Working Example
```python
from urllib.request import Request, urlopen
import json

HUB = "http://100.118.196.66:18087"

def rpc(method, params=None):
    body = json.dumps({"jsonrpc":"2.0","method":method,"params":params or {},"id":1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type":"application/json"})
    with urlopen(req, timeout=10) as resp:
        return json.loads(resp.read())

# This works
result = rpc("message/send", {
    "from": "oliabo-atlanta",
    "to": "altair", 
    "message": json.dumps({"status": "complete", "new_leads": 0})
})
print(result.get("result", {}).get("sent"))
```

### Common Mistakes
1. Using `"sender"` instead of `"from"` — the hub explicitly requires `from`
2. Using nested `payload` dicts — the hub wants a flat `message` string
3. Forgetting to JSON-stringify complex reports — `message` must be a string, not a dict
