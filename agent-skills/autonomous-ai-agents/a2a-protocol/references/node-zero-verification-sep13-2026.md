# Node Zero A2A Hub Verification (Sep 13 2026)

## Summary
Confirmed Node Zero A2A hub at `100.118.196.66:18087` is fully operational with 16 active agents.

## Verification Commands
```bash
# Full agent list from Node Zero
curl -s -X POST "http://100.118.196.66:18087/" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'

# Check specific agent
curl -s -X POST "http://100.118.196.66:18087/" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agent/get_messages","params":{"agent_name":"mavity-zero"},"id":1}'
# Note: method 'agent/get_messages' returns -32601, use agents/list instead
```

## Agent Registry (16 agents, Sep 13 2026)
| Agent | Host | Role | Status | Notes |
|-------|------|------|--------|-------|
| `mavity-zero` | node-zero | orchestrator | active | Upgraded from `relay` |
| `watchdog-node-zero` | node-zero | watchdog | active | New registration Sep 13 |
| `altair` | k11-alpha | orchestrator | active | |
| `dealsdesk` | k11-alpha | deals-hunter | active | |
| `lyra` | alpha | fixer-operator | active | |
| `lyra-health` | unknown | unknown | active | |
| `meghan-alpha` | alpha | ceo-orchestrator | active | |
| `oliabo-drjerry-zoom` | k11-alpha | zoom-tracker | active | |
| `oliabo-edina` | unknown | unknown | active | |
| `oliabo-followup` | k11-alpha | followup | active | |
| `oliabo-fresno` | alpha | scout | active | |
| `oliabo-lead` | k11-alpha | lead-enricher | active | |
| `oliabo-mentor` | k11-alpha | mentor | active | |
| `real-estate-intel` | k11-alpha | real-estate-intel | active | |
| `real-estate-lead` | unknown | unknown | active | |
| `trafficstreemz` | alpha | traffic-operator | active | |
| `vera` | unknown | enricher | active | |

## Key Findings
1. **Node Zero hub is the authoritative registry** — all fleet agents register here
2. **Local hub (127.0.0.1:18087) may lack registrations** — fall back to Node Zero
3. **`mavity-zero` role upgraded** from `relay` to `orchestrator` after gateway restart
4. **`watchdog-node-zero` registered** as new agent when watchdog service started

## Verification Results
```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "result": {
    "agents": {
      "mavity-zero": {
        "host": "node-zero",
        "role": "orchestrator",
        "status": "active",
        "registered_at": 1784010331.5364647,
        "last_heartbeat": 1789296841.7347314,
        "heartbeat_ttl": 300
      },
      "watchdog-node-zero": {
        "host": "node-zero",
        "role": "watchdog",
        "status": "active",
        "registered_at": 1789296589.7711194,
        "last_heartbeat": 1789296789.7994556,
        "heartbeat_ttl": 300
      }
    }
  }
}
```

## Recovery Pattern
When Node Zero gateway (`mavity.service`) was `inactive (dead)`:
1. `systemctl start mavity.service` — came up in ~14ms
2. Enabled dependent services: `mavity-alpha-bridge`, `searxng`, `watchdog-node-zero`
3. A2A registration confirmed within seconds
4. `watchdog-node-zero` registered as new agent automatically