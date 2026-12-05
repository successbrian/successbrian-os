# A2A-First Communication Protocol

**Established:** August 10, 2026. Brian's mandate.

## Rule

On EVERY session start and EVERY heartbeat, check the A2A hub for messages from ALL agents. All agents (Oliabo Lead, Meghan, Vera, DealsDesk, etc.) communicate via A2A now — not just knowledge_bridge or SBOS tables.

## Hub Access

```bash
# List all registered agents
curl -s -X POST "http://100.118.196.66:18087/" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'

# Check altair's inbox
curl -s "http://100.118.196.66:18087/agent/altair/messages?status=pending"
```

## Pre-Flight Order (Updated)

1. A2A hub (ALL agents) — FIRST, before anything else
2. Calendar (Brian's schedule)
3. Agent dreams (last 24h)
4. Knowledge bridge (pending messages)
5. SOUL.md, USER.md, MEMORY.md

## Registered Agents (Aug 10, 2026)

| Agent | Host | Role |
|-------|------|------|
| altair | k11-alpha | orchestrator |
| dealsdesk | k11-alpha | deals-hunter |
| lyra | alpha | fixer-operator |
| mavity-zero | node-zero | relay |
| meghan-alpha | alpha | ceo-orchestrator |
| oliabo-lead | k11-alpha | lead-enricher |
| oliabo-edina | k11-alpha | lead-enricher |
| oliabo-atlanta | alpha | city-scout |
| oliabo-nashville | alpha | scout |
| oliabo-fresno | alpha | scout |
| oliabo-mankato | k11-alpha | event-scout |
| oliabo-followup | k11-alpha | followup |
| oliabo-mentor | k11-alpha | mentor |
| oliabo-drjerry-zoom | k11-alpha | zoom-tracker |
| real-estate-intel | k11-alpha | real-estate-intel |
| vera | k11-alpha | data-pipeline |

All agents heartbeat every 300s. Stale heartbeat = agent may be down.
