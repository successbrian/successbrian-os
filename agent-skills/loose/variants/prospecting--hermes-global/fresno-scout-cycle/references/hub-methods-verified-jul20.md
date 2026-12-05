# A2A Hub Methods Verified Jan 20, 2026

## Working Patterns for Cron Mode

### Heartbeat
```python
rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
# Returns: {"status": "active", "pending_messages": N, "time": ...}
```

### Poll (Flat List Response)
```python
poll = rpc("message/poll", {"agent_id": AGENT})
r = poll.get("result", [])
msgs = r if isinstance(r, list) else r.get("messages", []) if isinstance(r, dict) else []
```

### Message Send (Top-Level 'message' Param)
```python
rpc("message/send", {
    "sender": AGENT,
    "to": "altair",
    "message": json.dumps(report)  # Top-level key, NOT nested in payload
})
# Returns: {"sent": true, "delivery": "queue", "pushed": false}
```

### Register
```python
rpc("agents/register", {
    "agentId": AGENT,  # camelCase
    "host": "alpha",
    "role": "scout",
    "metadata": {"capabilities": ["scout", "lead_generation"]}
})
# Returns: {"registered": AGENT, "heartbeat_ttl": 120}
```

### Discover (Fast Fleet Check)
```python
disc = rpc("rpc.discover", {})
# Returns: {"agents_known": [...], "agents_active": [...], "uptime": ...}
```

## Method Names (Hub v3.0.0)
- `agents/heartbeat` — snake_case params
- `agents/register` — camelCase agentId
- `message/poll` — snake_case agent_id
- `message/send` — snake_case sender/to, top-level message param
- `rpc.discover` — no params

## Spurious Errors
- Heartbeat may return error -32004 on active agents — check `agents/list` to verify
- Poll may return error -32004 on active agents — check `agents/list` to verify
- Both errors are benign when `agents/list` shows agent as active with correct host