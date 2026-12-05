# A2A Hub JSON-RPC 2.0 Format

**Last verified:** 2026-09-06  
**Hub endpoint:** `http://127.0.0.1:18087/` (localhost)

## Correct JSON-RPC 2.0 Request Format

The A2A hub requires **JSON-RPC 2.0** request format with `method` inside `params`:

```bash
curl -s -X POST http://127.0.0.1:18087/ \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "message/send",
    "params": {
      "from": "altair",
      "to": "meghan-alpha",
      "type": "escalation",
      "message": "Your message text here",
      "priority": "high"
    },
    "id": 1
  }'
```

**Success response:**
```json
{"jsonrpc": "2.0", "result": {"sent": true, "message_id": "1788754411.6225743-39", "to": "meghan-alpha", "delivery": "queue"}, "id": 1}
```

## Common Parameter Names (NOT `sender`/`recipient`/`content`/`body`)

| Correct | Wrong |
|---------|-------|
| `from` | `sender` |
| `to` | `recipient` |
| `message` | `content`, `body`, `text` |
| `type` | (escalation/alert/info/etc — varies by agent config) |
| `priority` | not always used |

## How to Discover the Correct Format

When you get `{"jsonrpc": "2.0", "error": {"code": -32601, "message": "Method not found: None"}, "id": null}`:
- The `method` is missing or misnamed
- The params object may be at the wrong nesting level
- **Root cause:** JSON-RPC 2.0 requires `{"jsonrpc":"2.0","method":"<method>","params":{...}}` — not a flat dict

## A2A Hub vs knowledge_bridge

The A2A hub (REST/JSON-RPC) and `altair.knowledge_bridge` (PostgreSQL) are **two separate systems**:

| | A2A Hub | knowledge_bridge |
|--|---------|-----------------|
| Transport | HTTP POST to :18087 | PostgreSQL INSERT |
| Format | JSON-RPC 2.0 | SQL |
| Best for | Real-time delivery | Durable record + fleet-wide queries |
| Requires | `curl` or `requests` | `psql` or `psycopg2` |

**Both are live (2026-09-06).** Use A2A for urgent/direct delivery; use knowledge_bridge for audit trail and fleet-wide broadcast.

## knowledge_bridge SQL Insert (when A2A is unavailable)

```sql
INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency, created_at)
VALUES ('altair', 'meghan-alpha', 'Subject line', 'Body text', 'critical', NOW())
RETURNING id;
```

**Urgency values:** `routine`, `important`, `critical` — NOT `high`, `low`, `normal` (those fail the CHECK constraint).

## Session Transcript (Sep 6, 2026)

First attempt — WRONG (missing JSON-RPC wrapper, wrong param names):
```bash
curl -s -X POST http://127.0.0.1:18087/message/send \
  -H "Content-Type: application/json" \
  -d '{"from":"altair","to":"meghan-alpha","type":"escalation","message":"...","priority":"high"}'
# → {"jsonrpc":"2.0","error":{"code":-32601,"message":"Method not found: None"},"id":null}
```

Second attempt — CORRECT (JSON-RPC wrapper + `method` in `params`):
```bash
curl -s -X POST http://127.0.0.1:18087/ \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"message/send","params":{"from":"altair","to":"meghan-alpha","type":"escalation","message":"...","priority":"high"},"id":1}'
# → {"jsonrpc":"2.0","result":{"sent":true,"message_id":"...","to":"meghan-alpha","delivery":"queue"},"id":1}
```
