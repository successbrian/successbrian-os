# Orchestrator Intermittent Registration - Jul 20, 2026 Observation

## Pattern Observed
During autonomous cycle execution, certain orchestrator/agent IDs may appear with inconsistent registration states:

| Agent ID | Expected Status | Observed Status | Action |
|----------|-----------------|-----------------|--------|
| oliao-atlanta | Registered or absent | status=None, host=None, role=None | Treat as unregistered |

## Detection and Handling

When an agent ID shows `status=None` or is absent from `agents_known`:
- **Do NOT retry `message/send`** - the registration is effectively purged
- **Log the observation** but continue to fallback orchestrators
- **Validate presence** via `rpc.discover` before next cycle

## Verified Safe Patterns
```python
# Check orchestrator presence before sending
discover = rpc("rpc.discover")
known_agents = discover.get("result", {}).get("agents_known", [])
valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]

for orch in valid_orchs:
    rpc("message/send", {"sender": AGENT, "to": orch, "message": json.dumps(payload)})
```

## Jul 20, 2026 Specific Findings
- `altair`: Active, received report ✅
- `meghan-alpha`: Active, received report ✅
- `oliao-atlanta`: Unregistered (status=None) - skipped (falls into the intermittent purge pattern)

This is a normal TTL expiry behavior when agents are not heartbeated for extended periods.