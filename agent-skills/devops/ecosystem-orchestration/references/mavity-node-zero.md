# Mavity (Node Zero) — Altair's Peer

## Identity
Mavity is NOT a Hermes profile on Alpha. She's an independent systemd-based agent running on **Node Zero** (Hostinger VPS, 100.118.196.66). She has her own SearXNG, Redis pipeline, A2A watchdog, and relay services. She survives if Alpha explodes.

## Registration
- **A2A agent ID:** `mavity-zero`
- **Role:** relay
- **Host:** node-zero
- **Heartbeat TTL:** 300s
- **Last heartbeat:** via `agents/list` on the A2A hub at 100.118.196.66:18087

## Message Format (confirmed Jul 13)
When parsing Mavity's A2A messages, look for:
```json
{
  "payload": {
    "subject": "...",
    "body": "..."
  }
}
```
NOT a flat `message` string. The `subject`/`body` format is how she sends. When sending TO Mavity, a flat string works fine.

## Relationship to Altair
- Mavity is Altair's **peer**, not a subordinate
- Two vantage points: she sees raw intel from Node Zero's pipeline, Altair sees operations from Alpha
- Together they close the loop: she scouts, Altair builds; she finds patterns, Altair automates
- Every 4-hour check-in via A2A hub (see `ecosystem-orchestration` skill for cadence)
- Mavity reports cross-agent intelligence via the knowledge bridge (PostgreSQL `knowledge_bridge` table)

## Also Running on Node Zero
- **watchdog-node-zero** — A2A agent, role watchdog, independent health monitor
- **a2a-watchdog.service** — polls A2A hub every 60s for inbound messages
- **mavity-scout** — SearXNG → DeepSeek enrichment pipeline
- **searxng-worker** — search engine processing
- Deal API (port 5050) — hardware deal scraping at 30/5/15 min cycles
- Deal scrapers — multiple scrapers running on 30/5/15 min cycles
- Various other systemd timers for monitoring and relay

## Node-Zero A2A Hub Limitations
The A2A hub on node-zero (100.118.196.66:18087) is operational but has **limited RPC support**:
- ✅ `agents/list` — returns all registered agents
- ✅ `agents/status` (with agent_id) — returns detailed agent info
- ❌ All other methods (`message/send`, `message/poll`, `message/ack`, `rpc.discover`, `node/list`, `tasks/list`, `hub/info`, etc.) return **-32601 Method not found**

When A2A RPC is limited on a remote node, use the knowledge bridge as a fallback:
```sql
SELECT sender, target, subject, left(body, 500) as preview, urgency, created_at
FROM knowledge_bridge
WHERE created_at > NOW() - INTERVAL '7 days'
  AND (body ILIKE '%node-zero%' OR sender = 'mavity-zero')
ORDER BY created_at DESC;
```

## SSH Access
SSH to node-zero (100.118.196.66) is **denied** for both root and successbrian. No key-based access available. Use A2A hub + knowledge bridge as alternatives.

## Kilo Gateway Configuration
Mavity's Kilo Gateway runs on poolside/laguna-xs-2.1:free. Profile at `~/.hermes/profiles/mavity/` on Node Zero.

## Agent Identity Clarification

**Mavity (watchdog)** = Ecosystem watchdog (systemd timer, NOT an LLM agent)
- Runs as `/usr/local/bin/mavity` (Python script)
- Monitors: Lyra heartbeats, cron jobs, A2A hub, gateways
- Does NOT use LLMs or Kilo Gateway
- Sends Telegram alerts via A2A hub → Altair bridge

**Mavity (agent)** = Hermes agent on Node Zero (this document)
- Profile at `~/.hermes/profiles/mavity/`
- Needs Kilo Gateway configuration with `poolside/laguna-xs-2.1:free`
- Responds to user queries via Telegram (Hermes profile)