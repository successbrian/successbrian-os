# Multi-Agent Communication System

Built July 5, 2026. Replaces Brian copy-pasting between TUIs.

## Knowledge Bridge (95% of traffic)

**Table:** `altair.knowledge_bridge` — persistent inter-agent messaging.

- Survives restarts, re-reads, midnight reboots
- Urgency levels: routine (read at next shift), important (read within 1 hour), critical (A2A alert)
- Every agent shift starts with `shift_briefing.py <agent-name> <hours>`
- Agents write via INSERT, read via `altair.universal_inbox` view
- Status flow: unread → read → acknowledged → actioned

## Shift Briefing (universal startup)

**Script:** `shift_briefing.py` — called by EVERY agent at start of EVERY shift.

Reads:
1. Dreams from subscribed agents (last N hours) via `altair.get_shift_briefing()`
2. Unread knowledge_bridge messages
3. Open questions from `altair.question_engine`

## Subscriptions

**Table:** `altair.subscription_list` — 30 subscriptions across 8 agents.

| Agent | Reads from |
|-------|-----------|
| Altair | 7 agents (all) |
| Meghan | 5 (Altair + revenue agents) |
| Lyra | 5 (Altair + Meghan + operations) |
| Oliabo | 3 (Altair + Meghan + Got Backup) |
| Got Backup | 3 (Altair + Meghan + Oliabo) |
| Blog Spec | 3 (Altair + Meghan + MunchEye) |
| MunchEye | 2 (Altair + Blog Spec) |
| DealsDesk | 2 (Altair + Meghan) |

## A2A Hub (5% of traffic)

For urgent direct messaging, watchdog commands, and cross-node coordination.
Hub at `http://100.118.196.66:18087` (Node Zero), JSON-RPC 2.0.

### Registration
Agents must register to send/receive messages:
```bash
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/register",\
       "params":{"agent_id":"altair","host":"k11-alpha",\
                 "role":"orchestrator","heartbeat_ttl":120}}'
```

### Agent List
```bash
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'
```

### Sending Messages
```bash
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"message/send",\
       "params":{"to":"mavity-zero","sender":"altair",\
                 "message":"Plain text message here"}}'
```

**Format note:** Mavity's messages use `subject` + `body` keys in the payload. Altair sends plain text string. Both work. When payload appears empty `{}`, check if the sender used a different key name.

### Polling Messages
```bash
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"message/poll",\
       "params":{"agent_id":"altair"}}'
```

Pushed delivery is unreliable (`pushed: false`). Agents must poll on schedule.

### Heartbeats
```bash
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/heartbeat",\
       "params":{"agent_id":"altair"}}'
```

### Available Methods
```
rpc.discover, ping, message/send, message/poll, message/ack,
message/push, message/broadcast, agents/list, agents/register,
agents/status, agents/heartbeat, agents/unregister, hub/status
```

### Health Check Pattern
Query all agent heartbeats, compute age from `last_heartbeat` vs current time:
- Age < TTL: OK
- Age < 3×TTL: STALE (warning)
- Age > 3×TTL: DEAD (escalate)

## Node Jump Architecture (Mavity ↔ Lyra)

Two nodes, mutual restart capability via SSH:

- **Mavity (Node Zero):** Polls A2A hub for Alpha's agent heartbeats. If Lyra/Altair go dark >15 min, SSHes into Alpha and restarts gateway(s).
- **Lyra (Alpha):** Polls A2A hub for Mavity's heartbeat. If Mavity goes dark, SSHes into Node Zero and restarts Mavity's services.
- **Altair (Alpha):** Polls A2A hub for everyone. Facilitates check-ins. Coordinates improvements.

SSH must work both ways (direct IP + Tailscale) before jump is operational. If SSH fails, the node is hard-down and needs manual attention.

See `references/node-jump-architecture.md` for full architecture diagram and setup status.

## Regular Check-ins (Altair ↔ Mavity)

Every 4 hours at 1:30a, 5:30a, 9:30a, 1:30p, 5:30p, 9:30p. Cron job ID: 4092b66f1bc6.

- **5:30am (weekdays):** Pre-brief sync. Mavity's overnight findings feed into Brian's 6:30am bus report.
- **9:30am + 5:30pm:** DealsDesk joins — deals huddle, what to buy, pipeline improvements.
- **Weekends:** Pow wow status, Monday prep.
- **Purpose:** Mavity sees the ecosystem from the data layer (intel input). Altair sees it from the operations layer (agents, crons, reports). Together they find and fix gaps.

## Check-in Cron Job

```json
{
  "name": "altair-mavity-checkin",
  "schedule": "30 1,5,9,13,17,21 * * *",
  "deliver": "local",
  "prompt": "Every 4h check-in with Mavity via A2A hub. Send message, poll reply, summarize. Context-aware: weekday 5:30am = pre-brief. Weekend = pow wow/prep."
}
```

## Pitfall

Agents in different systems (Hermes vs OpenClaw) see different cron lists. Verify both:
- Hermes: `cronjob list`
- OpenClaw: `cat ~/.openclaw/cron/jobs.json`
