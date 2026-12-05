# A2A Hub `from` Field Verification

**Date:** 2026-09-07  
**Session:** cron pipeline health check escalation to `meghan-alpha`

## Finding

The A2A hub at `http://100.118.196.66:18087/` requires the `from` field in `params`. The previous skill documentation incorrectly claimed `from` was wrong and should be replaced with `agentId`.

## Live Test

**Failing payload** (only `agentId`, no `from`):
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "message/send",
  "params": {
    "to": "meghan-alpha",
    "agentId": "altair",
    "payload": {"message": "...", "priority": "high"},
    "msg_type": "directive"
  }
}
```
**Response:** `{"code": -32001, "message": "from (agentId) required"}`

**Working payload** (both `from` and `agentId`):
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "message/send",
  "params": {
    "to": "meghan-alpha",
    "from": "altair",
    "agentId": "altair",
    "payload": {"message": "...", "priority": "high"},
    "msg_type": "directive"
  }
}
```
**Response:** `{"jsonrpc": "2.0", "id": "...", "result": {"sent": true, "message_id": "...", "to": "meghan-alpha", "pushed": false, "delivery": "queue"}}`

## Rule

Always include BOTH `from` and `agentId` in `params`, set to the sender agentId.
