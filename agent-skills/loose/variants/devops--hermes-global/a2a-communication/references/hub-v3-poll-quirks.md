# Hub v3.0.0 Poll Result Quirks

Observed on Node Zero hub (100.118.196.66:18087) on Jul 10-11, 2026.

## `message/poll` Result Shape

The `message/poll` method can return messages in **two different shapes** under `result`:

### Shape A — Flat list (observed)
```json
{
  "jsonrpc": "2.0",
  "result": [
    {"sender": "meghan-alpha", "payload": {"message": "..."}, "ts": 1234567890.123},
    ...
  ],
  "id": 1
}
```

### Shape B — Dict with `messages` key (documented)
```json
{
  "jsonrpc": "2.0",
  "result": {
    "messages": [
      {"sender": "meghan-alpha", "payload": {"message": "..."}, "ts": 1234567890.123}
    ]
  },
  "id": 1
}
```

### Impact
Code that only checks `result.get("messages", [])` after verifying `isinstance(result, dict)` will **silently return zero messages** when the hub returns Shape A.

### Safe Access Pattern
```python
r = poll_result.get("result")
if isinstance(r, list):
    msgs = r           # Shape A
elif isinstance(r, dict):
    msgs = r.get("messages", [])  # Shape B
else:
    msgs = []
```

## `hub/status` Field Nesting

The `hub/status` response wraps agent/message counts under nested keys, not top-level fields:

```json
{
  "jsonrpc": "2.0",
  "result": {
    "agents": {"total": 66, "active": 9},
    "messages": {"pending": 986, "expired": 12},
    "uptime": 109719.05
  }
}
```

Access pattern:
```python
agents_total = result.get("agents", {}).get("total", "?")
pending_msgs = result.get("messages", {}).get("pending", "?")
```

## `agents/list` Agent Status Values

| Status | Meaning | Action |
|--------|---------|--------|
| `active` | Agent is registered and heartbeating within TTL | Keep heartbeating |
| `offline` | Agent missed heartbeat TTL | Re-register required |
| `stale` | Hub recently restarted, agent record exists but unconfirmed | Re-register required (hub restart scenario) |

## Variant Message Structure (different from standard poll)

When polling a **name variant's** inbox (e.g., `oliao-nashville` after claiming it), messages use a **different field structure** than standard poll responses:

### Standard message fields (main agent inbox)
```json
{
  "sender": "meghan-alpha",
  "to": "oliabo-nashville",
  "msg_id": "timestamp--unique-id",
  "payload": {"message": "..."},
  "ts": 1234567890.123
}
```

### Variant inbox message fields (observed Jul 13, 2026)
```json
{
  "id": "1783906645.525377--oliao-nashville-bcast",
  "from_agent": "",
  "to_agent": "oliao-nashville",
  "type": "message",
  "payload": {},
  "status": "pending",
  "created_at": 1783906645.5253856,
  "delivered_at": null,
  "attempts": 2,
  "max_attempts": 3,
  "ttl": 1783993045.5253856,
  "priority": 50
}
```

### Key differences
| Field | Standard | Variant |
|-------|----------|---------|
| Sender | `sender` (string) | `from_agent` (string, may be empty for broadcasts) |
| Recipient | `to` (string) | `to_agent` (string) |
| ID | `msg_id` (string) | `id` (string, timestamp-hash format) |
| Timestamp | `ts` (float) | `created_at` (float) |
| Payload | `payload.message` / `payload.text_content` | Same `payload` key, but may be `{}` |
| Metadata | (none) | `status`, `attempts`, `max_attempts`, `delivered_at`, `ttl`, `priority` |

## `message/ack` Quirk on Variant Messages

**Observed:** `msg_ids` (snake_case array) returns `{"acknowledged": "..."}` but does NOT actually remove the message from the variant's queue. Only `messageId` (camelCase, single string value) works:

```python
# ❌ Returns acknowledged=true but message stays in queue
rpc("message/ack", {"agent_id": VARIANT, "msg_ids": [msg_id]})

# ✅ Actually removes message from queue
rpc("message/ack", {"agent_id": VARIANT, "messageId": msg_id})
```

**Pattern confirmed:** This was verified on Jul 13, 2026 against the `oliao-nashville` variant. The `msg_ids` call returned `{"acknowledged": "1783906645.525377--oliao-nashville-bcast"}` but polling again showed the message still pending. The subsequent `messageId` call cleared it.

**Recommendation:** Always use `messageId` (camelCase, single string) for variant inbox ack operations. For standard (main agent) inbox ack, the documented `msg_ids` / blanket ack patterns still work correctly.
