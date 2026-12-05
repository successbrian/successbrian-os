# A2A Hub Verification Pattern

## Verify A2A Hub Registration (every :30 cycle)

```
curl -s -X POST http://127.0.0.1:18087/ -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'
```

### Expected Output
```json
{"jsonrpc": "2.0", "result": {"agents": {"altair": {...}, "meghan-alpha": {...}, ...}}, "id": 1}
```

### Warning Signs
- **Empty agents list**: `{"jsonrpc":"2.0","result":{"agents":{}},"id":1}`
  - Sep 19 2026 observed: Hub process running (PID 6163) but agents={}
  - Possible causes: lost registrations after restart, hub DB connection issue, agents need to re-register
  - Action: check hub logs, consider restart to force re-registration
- **Connection refused**: Hub process down, agents can't communicate
- **Partial list**: Some agents missing, check their heartbeats

### Root Cause Investigation
```
ps aux | grep a2a_hub           # Is hub process running?
ss -tlnp | grep 18087           # Is it listening?
journalctl -u a2a-hub --since "1 hour ago"  # Check for errors
```

### Sep 19 2026 Finding
- Hub: active (PID 6163, since Sep 02)
- Port 18087: LISTENING
- Agents list: EMPTY ({"agents": {}})
- Outbox still functioning (messages delivered via successbrian-svc, not via A2A)
- Conclusion: Hub is up but agent registrations are lost. Not critical for outbox delivery but blocks agent-to-agent routing.
