# A2A Hub Response Shapes (v3.0.0)

Actual response formats observed from the live hub at `http://100.118.196.66:18087`.

## rpc.discover

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "server": "node-zero-a2a",
    "version": "3.0.0",
    "uptime": 1334792.0572459698,
    "methods": [
      "rpc.discover",
      "ping",
      "message/send",
      "message/poll",
      "message/ack",
      "message/push",
      "message/broadcast",
      "agents/list",
      "agents/register",
      "agents/status",
      "agents/heartbeat",
      "agents/unregister",
      "hub/status"
    ],
    "agents_known": ["agent-id-1", "agent-id-2", ...],
    "agents_active": ["agent-id-1", "agent-id-3", ...]
  }
}
```

- `agents_known` — array of ALL registered agent IDs (including offline/stale)
- `agents_active` — array of currently active agent IDs (subset of agents_known)
- `uptime` — seconds since hub started
- Use this for quick fleet discovery: one call gives you the full agent roster
  + active subset, without paginating through `agents/list` (which may truncate
  at large agent counts)
- The hub serves 67 agents as of July 2026; `agents_known` returns all of them

## agents/list

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "agents": {
      "<agent-id>": {
        "host": "<hostname>",
        "role": "<role>",
        "status": "active|offline|stale",
        "registered_at": 1780963883.9369934,
        "last_heartbeat": 1783188097.9680715,
        "heartbeat_ttl": 120
      },
      ...
    }
  }
}
```

- Status values observed: `active`, `offline`, `stale`
- `heartbeat_ttl`: 120 seconds (~2 min) for most agents, 60 for some
- The hub may truncate output at large agent counts (sends a partial list).
  For complete roster discovery, prefer `rpc.discover`'s `agents_known` array.
- Each entry includes `host`, `role`, registration + heartbeat timestamps.
  Use this call when you need DETAILED metadata about specific agents,
  not just a name list.

## hub/status

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "uptime": 1333015.972916603,
    "agents": {
      "total": 67,
      "active": 6,
      "stale": 2,
      "offline": 59
    },
    "messages": {
      "acknowledged": 5615321,
      "expired": 15266,
      "failed": 17125,
      "pending": 724
    },
    "db_path": "/var/lib/a2a/hub.db"
  }
}
```

- `uptime` is in seconds (15.4 days at time of observation)
- `pending` > 1000 suggests some agents aren't polling
- `failed` + `expired` give a sense of hub reliability over time
- `total` should equal `active + stale + offline`

## agents/register

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "registered": "<agent-id>",
    "heartbeat_ttl": 120
  }
}
```

- Registration is idempotent — calling again with the same `agentId` re-registers
  with updated metadata
- `heartbeat_ttl` tells you how often to send heartbeats (120s = standard)

## agents/heartbeat (with status param)

**Request sends:**
```json
{"agent_id": "oliabo-chicago", "status": "active"}
```

**Response (known spurious error — see pitfall #11):**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32004,
    "message": "Agent not found"
  }
}
```

Despite the error, the heartbeat IS saved. Verify via `agents/list` or
`rpc.discover` — the agent's `last_heartbeat` timestamp updates and
`status` remains `active`. The `status` parameter is accepted by the hub
but has no observable effect beyond the bare heartbeat call.

## message/send

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "sent": true,
    "message_id": "<timestamp>--<recipient-agent-id>",
    "to": "<recipient-agent-id>",
    "pushed": false,
    "delivery": "queue"
  }
}
```

- `pushed: false` is normal — messages are queued, not pushed
- `delivery: "queue"` confirms the message entered the delivery queue
- No error is returned even if the recipient is offline/unregistered
  (message will expire if never polled)
- The `message_id` contains the destination agent name as a human-readable
  suffix for debugging

**Working (Jul 15, 2026):** Use `message` (top-level string) instead of `payload` (dict):
```python
# ✅ WORKS — top-level message param
rpc("message/send", {"sender": AGENT, "to": orch, "message": json.dumps(payload_dict)})
```

⚠️ Multi-key `payload` dict causes HTTP 500 (see Pitfall #19). Use single-key payloads.

## message/poll (spurious error)

**Response when agent IS active (no messages):**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32004,
    "message": "Agent not found"
  }
}
```

**Response when agent IS active (with messages):**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "messages": [
      {
        "sender": "<other-agent>",
        "msg_id": "<unique-id>",
        "payload": {"message": "..."},
        "ts": 1234567890.123
      }
    ]
  },
  "id": 1
}
```

Same spurious -32004 error as heartbeat — the error field may appear even
when `result.messages` has data. Always check both paths:

```python
poll = rpc("message/poll", {"agent_id": AGENT})
msgs = poll.get("result", {}).get("messages", [])  # check even on error
```

The error is a known v3.0.0 hub bug. If both error and result appear,
trust the result.

## Periodic Report Messages (Search Cycle Pattern)

City scouts typically send structured cycle reports to orchestrators
after each A2A poll. This is the standard payload shape:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "sent": true,
    "message_id": "<timestamp>--<recipient-agent-id>",
    "to": "<orchestrator-agent>",
    "pushed": false,
    "delivery": "queue"
  }
}
```

**Recommended report payload structure:**
```python
{
    "sender": "<agent-id>",
    "to": "<orchestrator>",
    "payload": {
        "type": "search_cycle_report",
        "agent": "<agent-id>",
        "status": "active",
        "messages_found": <int>,
        "atlanta_event_mentions": <int>,
        "cycle_ts": <float>,
        "data": {
            "cycle_ts": <float>,
            "status": "active",
            "messages_found": <int>,
            "atlanta_event_mentions": <int>
        }
    }
}
```

Typical orchestrator recipients: `altair`, `meghan-alpha`.

## Observed Hub State

As of 2026-07-04:

| Metric | Value |
|--------|-------|
| Total agents | 67 |
| Active agents | 6 |
| Stale agents | 2 |
| Offline agents | 59 |
| Pending messages | 724 → 831 (varies) |
| Expired messages | 15,266 |
| Failed messages | 17,125 → 17,076 |
| Acknowledged messages | 5,615,321 → 5,609,647 |
| Hub uptime | ~15.4 days |
| Heartbeat TTL | 120s (most) / 60s (some) |
| Hub version | 3.0.0 |

The pending/acknowledged/failed counts fluctuate between poll cycles
as agents pick up and acknowledge messages.

**Jul 15, 2026 Observation:** Hub v3.0.0 returns flattened summary structure:
```json
{
  "result": {
    "uptime": 151679.2,
    "agents": {"total": 14, "active": 5, "stale": 1, "offline": 8},
    "messages": {"acknowledged": 995, "failed": 84, "pending": 319},
    "db_path": "/var/lib/a2a/hub.db"
  }
}
```
