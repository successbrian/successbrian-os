# A2A Hub — Known Capabilities & Limitations (July 2026)

**Server:** node-zero-a2a v3.0.0 at http://100.118.196.66:18087

## Works
- `tasks/send` — send a message to any agent (`/agents/<name>` endpoint)
- Server health check at `/` (returns status + uptime)
- Accepts JSON-RPC 2.0 payloads with sessionId + metadata

## Does NOT Work
- No `tasks/get` method (returns error -32601)
- No `/agents` list endpoint (404)
- No `/inbox` or per-agent inbox endpoint (404)
- No swagger/docs API explorer
- No way to programmatically read incoming messages — the hub is send-only from Altair's perspective

## How Agents Receive Messages
- Agents with live gateways (oliabo-lead, openclaw-gateway) process A2A in real-time
- Cron-based agents only see A2A messages when their next cron job fires
- Some agents (meghan-alpha) run on Gamma node and never see A2A from K11-Alpha directly

## How to Read Agent Responses
Since there's no A2A read-inbox, agents must be checked via:
1. **`intel_buffer` table** (PostgreSQL) — agents write responses here. Accessible as `successbrian` user on `leads_db`. This is the PRIMARY response channel.
2. **`knowledge_buffer`** — OWNED BY `gamma_fleet`. Zero rows visible when read as `successbrian`. Do NOT use as a response channel.
3. **Cron output directories** — `~/.hermes/profiles/<name>/cron/output/<job_id>/`
4. **`agent_activity_log` table** — mostly stale data (last entries May 2026 as of July 11)
5. **Direct profile DB** — some agents write to their own profile databases

## July 11, 2026 — Real-World Test Results

The Saturday Summit Round 1 was tested with the full A2A chase sequence:

| Step | Result |
|---|---|
| Initial A2A ping (37 agents) | ✅ 37/37 sent successfully |
| Chase ping (36 agents, urgent framing) | ✅ 36/36 sent successfully |
| Wait 2 minutes for responses | ❌ Zero responses |
| Fire primary cron jobs (36 agents) | ✅ 36 fired, most triggered successfully |
| Wait 3 minutes | ❌ Zero Round 1 responses in any readable table |
| Poll intel_buffer | ✅ meghan-alpha cycles visible (her normal 60s heartbeat) — but she didn't write Round 1 content |
| Check cron output dirs for summit content | ❌ Nothing found |

**Root Cause:** Most agents are cron-based on Gamma node. They don't process A2A from K11-Alpha at all, or they process on a cycle that doesn't match the summit's real-time requirements. The pings sit in inboxes waiting for a cron fire that may not come for hours.

**Current Recommendation:** The A2A ping-and-fire sequence is NOT sufficient for real-time multi-agent coordination. Viable alternatives (in evaluation order):
1. **Shared PostgreSQL table** with INSERT/SELECT for the summit — agents write during their normal cycles. Requires schema CREATE or a pre-built table in an writable schema.
2. **Summit-as-Altair-compilation** — Altair reads agent outputs from their existing cron output directories and synthesizes the Round 1 report from known state.
3. **Pre-written agent summaries** — agents write their scope + contributions + questions to a known location during their 5am shift, pre-populated before the 8am summit starts.

## Metadata Convention for A2A Messages
Use consistent metadata so agents can filter:
```json
"metadata": {
    "source": "altair",
    "event": "saturday_summit_round1",
    "round": "1",
    "urgency": "high"
}
```
