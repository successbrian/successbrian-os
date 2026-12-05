## Hub Status Defensive Pattern (Jul 26, 2026)

### Verified Response Shape
On Jul 26, 2026, the A2A hub returned:
```json
{
  "uptime": 390107,
  "agents": {
    "total": 12,
    "active": 10,
    "stale": 0,
    "offline": 2
  },
  "messages": {
    "acknowledged": 196,
    "dead": 4
  }
}
```

### Defensive Access Pattern
```python
hubst = rpc("hub/status")
h = hubst.get("result", {})
uptime = h.get("uptime", 0) if isinstance(h, dict) else 0
agents = h.get("agents", {}) if isinstance(h, dict) else {}
total_agents = agents.get("total", 0) if isinstance(agents, dict) else 0
active_agents = agents.get("active", 0) if isinstance(agents, dict) else 0
```

### Key Notes
- Hub status can return zero values (Pitfall #13)
- Always isinstance-check before accessing nested dicts
- heartbeat_ttl returned 300 seconds on registration (increased from previous 120)