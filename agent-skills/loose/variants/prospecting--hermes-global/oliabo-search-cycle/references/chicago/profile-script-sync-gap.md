# Profile Script Sync Gap — `oliabo-chicago-a2a-cycle.py`

## Discovery (2026-07-12 Cycle)

The **deployed profile script** at `scripts/oliabo-chicago-a2a-cycle.py` and the **reference copy** at `references/chicago/oliabo-chicago-a2a-cycle.py` have diverged.

### Bugs in Deployed Script (`scripts/oliabo-chicago-a2a-cycle.py`)

1. **Multi-key payload bug** — The `send_message` function passes a multi-key dict as the `payload` parameter:
   ```python
   send_message(orch, {
       "type": "search_cycle_report",
       "agent": AGENT,
       ...
   })
   # where send_message does:
   return rpc("message/send", {"sender": AGENT, "to": to_agent, "payload": payload})
   ```
   This triggers HTTP 500 on hub v3.0.0 (`"Internal error: cannot access local variable 'text_content'"`). Reports appear to fail with `sent: false` even when the orchestrator IS registered.

2. **No orchestrator validation** — The script blindly sends to all configured orchestrators without checking if they're on the hub via `rpc.discover` or `agents/list`.

### Fix in Reference Copy (`references/chicago/oliabo-chicago-a2a-cycle.py`)

The reference copy already has both fixes:

```python
def send_message(to_agent, payload):
    """Send a message using top-level 'message' string (avoids HTTP 500)."""
    return rpc("message/send", {
        "sender": AGENT,
        "to": to_agent,
        "message": json.dumps(payload)   # top-level param, not nested payload dict
    })
```

And validates orchestrators before sending:

```python
valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]
invalid_orchs = [o for o in ORCHESTRATORS if o not in known_agents]
```

## Source of Truth

The **canonical** cycle script lives at `scripts/chicago/oliabo-chicago-a2a-cycle.py` (the `scripts/` directory within the skill). The copy at `references/chicago/oliabo-chicago-a2a-cycle.py` is a stale snapshot and should NOT be used as the sync source.

Copy the canonical version over the deployed version:

```bash
cp ~/.hermes/profiles/oliabo-chicago/skills/prospecting/oliabo-search-cycle/scripts/chicago/oliabo-chicago-a2a-cycle.py \
   ~/.hermes/profiles/oliabo-chicago/scripts/oliabo-chicago-a2a-cycle.py
```

The `scripts/<city>/` directory is the authoritative deployable artifact. The `references/<city>/` directory holds session notes, cycle logs, and historical snapshots — not canonical scripts.

Then re-run to verify reports are delivered.

## Confirmed Orchestrator Status (2026-07-12)

| Orchestrator | On Hub? | Status |
|-------------|---------|--------|
| `meghan-alpha` | ✅ Yes | role=ceo-orchestrator, host=alpha, active |
| `oliabo-lead` | ✅ Yes | reachable via `message/send` |
| `altair` | ❌ No | Not registered on this hub. Skip permanently. |

## How-to: Verify Orchestrator Reachability

```python
from urllib.request import Request, urlopen
import json

HUB = "http://a2a-hub:18087"

def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=10) as resp:
        return json.loads(resp.read())

# List all agents and their status
result = rpc("agents/list")
agents = result.get("result", {}).get("agents", {})
for aid, info in sorted(agents.items()):
    print(f"{aid:30s} | status={info.get('status','?')} | role={info.get('role','?')} | host={info.get('host','?')}")
```
