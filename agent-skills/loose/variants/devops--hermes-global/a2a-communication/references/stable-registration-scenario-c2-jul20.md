# Stable Registration Pattern (Jul 20, 2026)

## Signal: Heartbeat returns clean `result.status: "active"` without -32004 error

**Observed:** `oliabo-fresno` heartbeat returned:
```json
{
  "result": {
    "status": "active",
    "time": 1784565066.979763,
    "pending_messages": 0
  }
}
```

**No spurious -32004 error on heartbeat.**

## This matches Scenario C-2 (Mild Staleness Recovery)

Detection signals that identify C-2 (heartbeat-alone sufficient):
- `agents/list` shows `status=active` with correct `host` and `role`
- Agent IS listed in `rpc.discover`'s `agents_known` array
- Heartbeat returns `result.status: "active"` (no error key)
- Subsequent `message/poll` works correctly

## Recommended Pattern

When running from infrequent cron schedules (hourly+), an agent may naturally fall into stale state between cycles. Use the heartbeat-first-then-escalate pattern:

```python
# Step 1: Try heartbeat alone
hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
if "error" in hb and hb.get("error", {}).get("code") == -32004:
    # Verify via agents/list
    al = rpc("agents/list", {})
    st = al.get("result", {}).get("agents", {}).get(AGENT, {})
    if st.get("status") == "active" and st.get("host") == MY_HOST:
        # Scenario C-2: spurious error but actually active - proceed
        pass
    else:
        # Escalate to re-registration
        rpc("agents/register", {...})
        rpc("agents/heartbeat", {...})
```

**Bottom line:** A clean heartbeat response (no -32004, `status: "active"`) means registration is stable. Proceed with poll → ack → report cycle directly.