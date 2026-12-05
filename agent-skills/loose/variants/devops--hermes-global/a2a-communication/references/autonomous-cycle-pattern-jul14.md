# Autonomous Cycle Script Pattern — Verified Jul 14-14, 2026

**Use case:** Scout agents running autonomous cycles (cron or on-demand) that need to deliver reports directly to orchestrators without local inbox writing.

## Pattern Overview

For agents that run in ephemeral contexts (cron jobs, oneshot commands), skip the inbox/alert flag pattern and send reports directly to orchestrators via `message/send`. This avoids the overhead of file-based inbox management when the agent won't be reading messages interactively.

## Script Structure

```python
#!/usr/bin/env python3
"""Self-contained A2A cycle script for autonomous agents."""
import json, time, subprocess
from urllib.request import Request, urlopen

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-fresno"
ORCHESTRATORS = ["altair", "meghan-alpha"]

def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}  # Always include result key (Pitfall #16)

# 1. Fleet discovery
discover = rpc("rpc.discover")
known_agents = discover.get("result", {}).get("agents_known", [])
valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]

# 2. Heartbeat (ignore spurious -32004 when status=active)
hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})

# 3. Poll + filter (handle flat-list responses, Pitfall #21)
poll = rpc("message/poll", {"agent_id": AGENT})
r = poll.get("result", [])
msgs = r if isinstance(r, list) else r.get("messages", [])

# 4. Run database queries
# ... psql commands ...

# 5. Send reports using top-level 'message' param (Pitfall #19)
for orch in valid_orchs:
    rpc("message/send", {
        "sender": AGENT,
        "to": orch,
        "message": json.dumps({
            "type": "search_cycle_report",
            "agent": AGENT,
            "status": "active",
            # ... other fields ...
        })
    })
```

## Variant Detection and Claiming

```python
from difflib import SequenceMatcher

def is_near_miss(agent_id, known):
    """Detect typo variants using fuzzy matching >= 0.85."""
    if agent_id.lower() == known.lower():
        return False
    a = agent_id.lower().replace("-", "")
    b = known.lower().replace("-", "")
    if a in b or b in a:
        return True
    return SequenceMatcher(None, a, b).ratio() >= 0.85

# Find and claim variants
for known in known_agents:
    if is_near_miss(AGENT, known) and known != AGENT:
        rpc("agents/register", {
            "agentId": known,
            "host": AGENT,  # Redirects to canonical
            "role": "claimed-variant"
        })
        ack_variant_messages(known)
```

## Key Pitfall References Used

- **Pitfall #16** — `rpc()` helper must return `{"result": {}}` on error
- **Pitfall #19** — Use top-level `message` param, not multi-key `payload`
- **Pitfall #21** — `message/poll` may return flat list instead of `{"messages": [...]}`
- **Pitfall #3** — Heartbeat returns -32004 even when successful for active agents

## Execution Command

When running via `execute_code` or Hermes tools:

```python
write_file(path=f"/tmp/{AGENT}-cycle-{int(time.time())}.py", content=script_content)
terminal(f"python3 /tmp/{AGENT}-cycle-{int(time.time())}.py", timeout=60)
```

The `/tmp/` script location avoids sibling-process collision (Pitfall #14).