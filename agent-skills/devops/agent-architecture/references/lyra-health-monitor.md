# Lyra Health Monitor — June 9, 2026

Lyra was reoriented from "Meghan's assistant" to ecosystem health monitor and workflow coordinator.

## Core Mission

Every 15 minutes:
1. Heartbeat on A2A hub
2. Call `agents/list` to get full agent census
3. Check every agent's: status (active/offline/stale), last_heartbeat vs TTL
4. Flag agents that should be running but are down
5. Report to altair and meghan-alpha

## Agents That Should Always Be Running

altair, vera, lyra, dead-mlm, instagram-scraper, gundry-followers, general-scout

## Report Format

```
Lyra Health Check: X agents total, Y active, Z offline/stale.
GOOD: agent1, agent2...
PROBLEMS: agent4 (offline since HH:MM), agent5 (stale...)
```

## Cron

- Health check every 15 min (`*/15 * * * *`)
- Could also send a brief "all clear" or "problems found" depending on state
