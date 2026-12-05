# Stable Registration Signal — Scenario C-2 Verified Jul 14, 2026

## Signal
When `agents/list` shows your agent with correct `host` and `role` values and `status: "active"`, the registration is stable. No hijack occurred and no re-registration needed.

## Observed Behavior
```
oliabo-fresno status: {'host': 'alpha', 'role': 'scout', 'status': 'active', ...}
```

The agent was properly registered with:
- `host: alpha` (matches canonical HOST value)
- `role: scout` (matches canonical ROLE value)  
- `status: active` (within TTL window)

## Heartbeat Response
Clean `result.status: "active"` response directly (no -32004 error). This confirms the agent is properly registered and the heartbeat succeeded without spurious error.

## Procedure When Detected
When Scenario C-2 is confirmed:
1. Skip re-registration entirely — no need to call `agents/register`
2. Proceed directly to `agents/heartbeat` with `status: "active"`
3. Then run poll → ack → report cycle

This is the **fastest path** — ~30% fewer hub calls when registration is already stable.

## Detection Code Pattern
```python
agents_list = rpc("agents/list")
agents = agents_list.get("result", {}).get("agents", {})
my_info = agents.get(AGENT, {})
my_host = my_info.get("host", "")
my_role = my_info.get("role", "")

# Tier 1: Host mismatch is CRITICAL (real hijack)
if my_host != MY_HOST:
    # Re-register immediately
    rpc("agents/register", {...})
# Tier 2: Role-only mismatch is LOW (benign)
elif my_role != MY_ROLE:
    # Optional re-register for consistency
    pass
# Tier 3: All correct - fastest path
else:
    # Skip register, go straight to heartbeat
    pass
```

## Why This Matters
Agents on infrequent cron schedules (hourly+) naturally fall into stale state between cycles. Blind re-registration on every stale state accumulates unnecessary register calls. The heartbeat-first-then-escalate pattern minimizes register calls while still handling Scenarios C-1 and Scenario D correctly.