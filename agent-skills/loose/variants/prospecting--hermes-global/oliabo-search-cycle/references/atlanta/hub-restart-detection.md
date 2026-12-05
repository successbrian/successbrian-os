# Hub Restart Detection

## First Observed: Jul 7, 2026

The A2A hub at `100.118.196.66:18087` was restarted ~1.7 hours before the Jul 7 13:33 UTC cycle. Uptime was 6,196 seconds.

## Investigation Script

The following script can be run to investigate hub state changes. It checks hub/status, rpc.discover, and agents/list to build a complete picture of the post-restart fleet.

```python
#!/usr/bin/env python3
"""Investigate hub state change."""
import json, urllib.request, time

HUB = "http://100.118.196.66:18087"

def rpc(method, params=None, timeout=15):
    payload = json.dumps({"jsonrpc": "2.0", "method": method,
                          "params": params or {}, "id": 1})
    try:
        req = urllib.request.Request(
            HUB + "/jsonrpc", data=payload.encode(),
            headers={"Content-Type": "application/json",
                     "User-Agent": "oliabo-atlanta/1.0"},
            method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

hub_status = rpc("hub/status", {})
print("=== HUB STATUS ===")
print(json.dumps(hub_status, indent=2))

discover = rpc("rpc.discover", {})
dr = discover.get("result", {})
ak = dr.get("agents_known", [])
aa = dr.get("agents_active", [])
print(f"\navailable ({len(ak)}): {ak}")
print(f"active ({len(aa)}): {aa}")

agents_list = rpc("agents/list", {})
al = agents_list.get("result", {})
agents = al.get("agents", {})
print(f"\n=== AGENTS LIST ({len(agents)} total) ===")
for aid, info in sorted(agents.items()):
    status = info.get("status", "?")
    role = info.get("metadata", {}).get("role", "?")
    host = info.get("host", "?")
    print(f"  {aid}: status={status}, role={role}, host={host}")
```

## Key Metrics to Compare

| Metric | Pre-Restart Baseline (Jul 5-6) | Post-Restart (Jul 7) |
|--------|-------------------------------|---------------------|
| Total Agents | 66 | 15 |
| Active Agents | 6-12 | 13 |
| Pending Messages | ~800 (terminal) | 26 |
| Expired | 2,266 (terminal) | 28 |
| Hub Uptime | N/A (hours/days) | ~1.7 hours |
| Orchestrators | altair, meghan-alpha, oliabo-lead | meghan-alpha only |

## What Survives a Restart

| Asset | Survives? | Notes |
|-------|-----------|-------|
| Agent registrations | ❌ No | Must re-register |
| Pending messages | ❌ No | Cleared |
| Expired messages | ❌ No | Reset to ~28 |
| Orchestrator reachability | ❌ No | Only `meghan-alpha` survived Jul 7 restart |
| Near-miss variants | ❌ Partially | `olliabo-atlanta` still present after restart (suggests variant is registered by another process, not hub state) |
| Pipeline DB state | ✅ Yes | DB is separate from hub — all pipeline data preserved |
| Cycle state files | ✅ Yes | Local filesystem state preserved |

## Recovery Pattern

1. Agent re-registration works (Scenario B flow)
2. Only `meghan-alpha` was present post-restart — send hub_state_change report to it
3. Missing orchestrators (`altair`, `oliabo-lead`) may re-register on future cycles — do NOT remove from valid list permanently after one absence
4. The hub returned to normal agent cycling within one cycle (13/15 active immediately, which is the highest active ratio ever observed)