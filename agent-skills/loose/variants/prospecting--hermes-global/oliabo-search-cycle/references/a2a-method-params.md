# A2A Hub Method Parameter Format Reference (Jul 19, 2026)

## Method: message/send
**Correct format (verified working):**
```json
{"content": "<json_report>", "to": "<agent_name>"}
```

**Incorrect format (returns -32001 error):**
```json
{"sender": "...", "recipients": [...], "content": "..."}
```

## Method: message/poll
**Correct format:**
```json
{"agent_id": "<agent_name>"}
```

**Incorrect (returns -32601 error):**
```json
{"agent_id": "<agent_name>"}  // under wrong method name
```

## Method: agents/heartbeat
**Format:**
```json
{"agent_id": "<agent_name>", "status": "<state>"}
```

## Available Methods (rpc.discover)
- rpc.discover
- ping
- message/send
- message/poll
- message/ack
- message/push
- message/broadcast
- agents/list
- agents/register
- agents/status
- agents/heartbeat
- agents/unregister
- hub/status