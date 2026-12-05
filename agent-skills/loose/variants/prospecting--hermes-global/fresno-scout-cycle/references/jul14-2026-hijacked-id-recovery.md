# Hijacked Canonical ID Recovery — Jul 14, 2026

## Incident
During routine cycle execution, `oliabo-fresno` was found with:
- `host: K11-ALPHA` (incorrect - pointing to Chicago scout's host)
- `role: scout` (correct)
- `status: active`

The agent ID was **re-registered under a different scout's variant system** before the Fresno scout could claim it. This triggered Pitfall #22 (canonical ID hijacked by another scout's name-variant detection).

## Detection Signal
```python
agents_list = rpc("agents/list")
agents = agents_list.get("result", {}).get("agents", {})
our_info = agents.get(AGENT, {})
our_status = our_info.get("status", "unregistered")
our_host = our_info.get("host", "none")
our_role = our_info.get("role", "none")

id_hijacked = (our_status == "active" and (our_host != HOST or our_role != ROLE))
```

When this evaluates `True`, immediate re-registration is required:
```python
if id_hijacked:
    rpc("agents/register", {"agentId": AGENT, "host": HOST, "role": ROLE,
                            "metadata": {"capabilities": ["lead-scouting", "fresno-territory"]}})
```

## Root Cause
Another scout's fuzzy-matching variant system (likely `oliabo-chicago` or `oliabo-nashville`) claimed `oliabo-fresno` as a "name-variant" before the Fresno scout could register. The `agents/list` response showed:
- `oliabo-fresno` was active with wrong host
- `oliabo-edina` was stale with `host=oliabo-fresno` (variant claiming)

## Resolution
The Fresno cycle script's hijacking detection (Pitfall #22) correctly identified and fixed the issue:
1. Detected hijack on `agents/list` check
2. Re-registered with correct `host=alpha`
3. Sent heartbeat to confirm active status

## Post-Recovery Verification
```
oliabo-fresno: status=active, host=alpha, role=scout
```

## Prevention Note
This is the inverse of Pitfall #2 (typo variants intercepting messages). Here, the **correct canonical ID** was pre-registered by mistake. All new city scouts should check their own `agents/list` entry on first registration and every subsequent cycle.