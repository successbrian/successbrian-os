# A2A Hub — ID Hijack Detection & Re-registration (Aug 28, 2026)

## Scenario

Agent `oliabo-chicago` detected as already registered on hub with wrong metadata:

| Field | Hub Value | Expected |
|-------|-----------|----------|
| host | k11-alpha | (local hostname) |
| role | prospector | city-scout |
| status | active | active |

This is **Pitfall #22** — canonical ID hijacked by another scout's variant detection system.

## Detection Code

```python
agents = rpc("agents/list", {})
our_info = agents.get("result", {}).get("agents", {}).get(AGENT, {})
our_status = our_info.get("status", "unregistered")
our_host = our_info.get("host", "none")
our_role = our_info.get("role", "none")

id_hijacked = (our_status == "active" and
               (our_host != os.uname().nodename or our_role != ROLE))

if id_hijacked:
    # Re-register to reclaim canonical ID
    rpc("agents/register", {"agentId": AGENT, "host": os.uname().nodename, "role": ROLE,
        "metadata": {"capabilities": CAPABILITIES}})
```

## Verification (Aug 28, 2026)

- **Agent**: oliabo-chicago
- **Detected**: host=k11-alpha, role=prospector (status=active)
- **Action**: Re-registered with correct host/role
- **Result**: `{"registered": "oliabo-chicago", "heartbeat_ttl": 300}`
- **Post-reclaim heartbeat**: `{"status": "active", "time": 1787879032.556383, "pending_messages": 0}`
- **Messages found**: 0 pending directives

## Root Cause

Another active scout (likely oliabo-fresno or oliabo-nashville) has fuzzy variant detection that matches `oliabo-chicago` as a typo variant of their agent ID. The variant system registers the "variant" (actually the canonical ID of another scout) with `role: name-variant` and `host: <their-host>`.

## Prevention

Every scout cycle should check own agent ID metadata on startup, not just existence:

```python
# Two-tier check
if my_host != MY_HOST:
    # CRITICAL — real hijack
    re_register()
elif my_role != MY_ROLE:
    # LOW — role-string drift
    re_register()
else:
    # Clean — no action
    pass
```

## Related

- `references/chicago-intel-aug26-2026.md` — Chicago event intel (historical Jun 24, no cross-promo)
- `references/oliabo-fresno-scout-cycle-pattern-aug2026-v2.md` — Corrected A2A pattern with 'from' param