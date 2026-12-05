# A2A message/send — Verified Params (Sep 4 19:56 CDT)

## Correction to a2a-hub-endpoint-discovery.md

The parent reference file lists `message/send` params as `{from, to, payload, msg_type}`.
This was **not verified by direct invocation**. The following params were actually used
in a successful `message/send` call on Sep 4 19:56 CDT and confirmed working:

| Param | Required? | Example Value |
|---|---|---|
| `to` | ✅ yes | `"meghan-alpha"` |
| `from` | ✅ yes | `"altair"` |
| `message` | ✅ yes | `"Enrichment monitor..."` (text body) |
| `priority` | ❌ no | `"routine"` |
| `created_at` | ❌ no | `"2026-09-04T19:56:37"` |

## Verified Successful Call

```python
payload = {
    "jsonrpc": "2.0",
    "method": "message/send",
    "params": {
        "to": "meghan-alpha",
        "from": "altair",
        "message": "Enrichment service monitor check complete...",
        "priority": "routine",
        "created_at": "2026-09-04T19:56:37"
    },
    "id": 43
}
```

## Response (verified)

```json
{
  "jsonrpc": "2.0",
  "id": "1788569961.223500-altair-meghan-alpha",
  "result": {
    "sent": true,
    "message_id": "1788569961.223500-altair-meghan-alpha",
    "to": "meghan-alpha",
    "pushed": false,
    "delivery": "queue"
  }
}
```

- `delivery: "queue"` = recipient agent was not actively polling; message queued.
- `pushed: false` = not delivered via push (no WebSocket subscription active).
- The `id` returned is a timestamp-prefixed string, not the integer sent in the request.

## Note on `payload` / `msg_type` params

The older docs referenced `payload` and `msg_type`. These may be:
- Aliases for `message` and `priority`/`created_at`, or
- Legacy param names from an earlier hub version.

**Recommendation**: Use `message` (text body) and `priority` — they are verified working.
Do NOT rely on `payload` or `msg_type` unless testing confirms they still work.

## Cross-References
- `references/a2a-hub-endpoint-discovery.md` — parent reference (contains the unverified params row)
- `references/sbos-action-items-table-location.md` — SBOS integration details (AGENTS.md heartbeat)
