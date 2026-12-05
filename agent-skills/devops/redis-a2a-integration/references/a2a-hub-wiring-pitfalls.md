# A2A Hub Wiring Pattern — Jul 21, 2026

## Hub Status

- **IP:** 100.118.196.66:18087 (node-zero)
- **Version:** 3.0.0
- **Protocol:** JSON-RPC 2.0 over HTTP POST
- **Status:** LIVE. ~17 registered agents (10 active, 7 stale)
- **Old hub (100.118.53.47):** DEAD — do not use

## Common Pitfalls

### 1. `message/send` requires `payload` as a dict

Messages sent WITHOUT a `payload` dict will appear to succeed (`sent: true`) but will NOT show up in the target agent's `message/poll` results. Always include:
```python
"payload": {
    "message": "...",
    "type": "status_update",
    ...
}
```

### 2. Broadcasts DO appear in agent inboxes

Contrary to initial assumption, `message/broadcast` messages appear in each agent's `message/poll` results. The `supervisors` agent was created specifically to capture all broadcasts for the triage council.

### 3. Agent heartbeat TTL varies

Agents have `heartbeat_ttl` of either 120s or 300s depending on how they registered. Bridge-managed agents get 300s from `agents/register`. Agents registered by their own code may get 120s. Keep heartbeat intervals < TTL/2.

### 4. Registration is persistent but not permanent

If an agent stops heartbeating, its status changes to "offline" after TTL expires. The registration stays in the hub but the agent won't receive messages until it heartbeats again. After extended downtime (>24h), the hub may drop the registration entirely.
