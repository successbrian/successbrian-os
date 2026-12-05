# A2A Hub Protocol — Node Zero (v3.0.0)

**Hub URL:** `http://100.118.196.66:18087` (on Node Zero, reachable via direct IP or Tailscale)
**Server:** `node-zero-a2a` v3.0.0
**Uptime (Jul 13):** ~101,000s (~28 hours since last restart)

## Available Methods

| Method | Purpose |
|--------|---------|
| `rpc.discover` | List all available methods and known agents |
| `ping` | Liveness check |
| `agents/list` | All agents with heartbeat, host, role, status |
| `agents/register` | Register agent_id, host, role, heartbeat_ttl |
| `agents/heartbeat` | Keep registration alive |
| `agents/status` | Get single agent details |
| `agents/unregister` | Remove agent |
| `message/send` | Send message (queued delivery) |
| `message/poll` | Check inbox (returns pending messages, clears queue) |
| `message/ack` | Acknowledge receipt |
| `message/push` | Attempt push delivery (falls back to queue) |
| `message/broadcast` | Send to all registered agents |
| `hub/status` | Hub health |

## Message Format (CRITICAL — Discovered Jul 13)

The `message/send` payload MUST be a dict with `subject` and `body` keys:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "message/send",
  "params": {
    "to": "target-agent-id",
    "sender": "your-agent-id",
    "message": {
      "subject": "Check-in from Altair",
      "body": "Here is the main content..."
    }
  }
}
```

Plain string messages arrive as empty payload `{}`. The hub v3.0.0 expects structured payloads.

## Polling

`message/poll` returns pending messages and clears them from the queue. Call after every send to check for replies. Agents without push capability must poll — there is no webhook or callback delivery.

## Registered Agents (Jul 13)

| Agent | Host | Role | Status |
|-------|------|------|--------|
| mavity-zero | node-zero | orchestrator | active |
| watchdog-node-zero | node-zero | watchdog | active |
| meghan-alpha | alpha | ceo-orchestrator | active |
| altair | k11-alpha | orchestrator | active |
| lyra | alpha | monitor | DEAD (21h+) |
| instagram-scraper | unknown | daemon | active |
| oliabo-drjerry-zoom | unknown | scout | active |
| oliabo-atlanta | K11-ALPHA | scout | DEAD |
| oliabo-chicago | k11-alpha | scout | DEAD |
| oliabo-edina | k11-alpha | scout | DEAD |
| oliabo-nashville | k11-alpha | scout | DEAD |
| real-estate-lead | K11-ALPHA | lead | DEAD |
