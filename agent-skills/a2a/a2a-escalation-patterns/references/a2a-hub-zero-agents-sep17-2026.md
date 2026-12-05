# A2A Hub Zero Agents — Sep 17, 2026

## Problem

A2A hub on port 18087 returned `{}` (empty agent map) when queried via `agents/list`. All `message/send` attempts failed with JSON-RPC parse errors regardless of correct parameters.

## Session Context

During the Sep 17 11:50 CDT pipeline health check, Altair attempted to escalate critical findings to meghan-alpha via A2A hub (localhost:18087). The hub was running (systemd active, PID 6163) but had **zero registered agents**. `agents/list` returned `{"agents": {}}`.

## Escalation Path Used (Fallback)

Since A2A delivery was impossible, escalation succeeded via:
1. **knowledge_bridge** INSERT into `altair.knowledge_bridge` (target='meghan-alpha') — confirmed INSERT 0 1
2. **A2A inbox file** written to `~/A2A-INBOX.md` — file-based poller picks up on next cycle

## Detection

```python
agent_list = send_a2a_jsonrpc("agents/list", {})
if not agent_list.get("result", {}).get("agents"):
    # HUB HAS ZERO AGENTS — bypass A2A entirely
```

## Root Cause

Agent registration is separate from hub operation. A hub can run with no agents if registration hasn't happened or was reset.

## Impact

Any escalation relying solely on A2A hub delivery will fail silently. Always pre-check `agents/list` before attempting `message/send` for critical alerts.

## Resolution

- Primary: `knowledge_bridge` table INSERT (psql, synchronous, no scan/approval)
- Secondary: `~/A2A-INBOX.md` file write (picked up by file-based A2A poller)
- Tertiary: Redis outbox push (if configured)

## Verification

After fallback escalation, confirm receipt:
1. `SELECT * FROM knowledge_bridge WHERE target='meghan-alpha' ORDER BY created_at DESC LIMIT 1`
2. Check `~/A2A-INBOX.md` for the message content
