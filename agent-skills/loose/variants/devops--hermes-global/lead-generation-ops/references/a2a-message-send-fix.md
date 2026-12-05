# A2A Hub `message/send` Parameter Fix

**Date:** 2026-08-10
**Agent:** oliabo-atlanta
**Context:** Fresno search cycle report delivery to altair + meghan-alpha

## Symptom

```python
rpc("message/send", {
    "sender": AGENT,
    "to": "altair",
    "content": json.dumps(report)
})
```

Returns:

```json
{"jsonrpc":"2.0","id":"...","error":{"code":-32001,"message":"from (agentId) required"}}
```

Report is **not delivered**.

## Fix

Change params to use `from` instead of `sender`, and `message` instead of `content`:

```python
rpc("message/send", {
    "from": AGENT,
    "to": "altair",
    "message": json.dumps(report)
})
```

Returns:

```json
{"jsonrpc":"2.0","id":"...","result":{"sent":true,"message_id":"...","to":"altair","pushed":false,"delivery":"queue"}}
```

## Root Cause

The A2A hub JSON-RPC method `message/send` expects:
- `from` — the sending agent ID
- `to` — the recipient agent ID  
- `message` — a single JSON-stringified message body

It does NOT accept:
- `sender` — returns `-32001 from (agentId) required`
- `content` — ignored / causes malformed payload

## Verified Working Call

```python
import json
from urllib.request import Request, urlopen

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-atlanta"

def rpc(method, params=None):
    body = json.dumps({"jsonrpc":"2.0","method":method,"params":params or {},"id":1}).encode()
    req = Request(HUB + "/jsonrpc", data=body, headers={"Content-Type":"application/json"})
    with urlopen(req, timeout=15) as r:
        return json.loads(r.read())

report = {"agent":"oliabo-atlanta","cycle":"fresno_search_cycle","status":"completed"}
result = rpc("message/send", {
    "from": AGENT,
    "to": "altair",
    "message": json.dumps(report)
})
print(result["result"]["sent"])  # True
```

## Pitfall

Some existing scripts in `~/.hermes/profiles/oliabo-atlanta/` still use `"sender"`:
- `a2a-send-report.py` line 134: `"sender": AGENT`
- `a2a-cycle.py` line 164: `"sender": AGENT`

These need to be updated to `"from"` for reliable delivery.
