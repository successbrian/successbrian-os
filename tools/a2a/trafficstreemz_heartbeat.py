#!/usr/bin/env python3
"""A2A heartbeat + registration for trafficstreemz.

Restores trafficstreemz to the A2A hub (was missing entirely — profile had no
cron jobs and no heartbeat mechanism, so the gateway (PID 25052) ran but the
agent never stayed registered; hub TTL is 300s).

Mirrors the proven oliabo-drjerry-zoom a2a_heartbeat.py pattern (root crontab,
every 2 min, staying well inside the 300s TTL). Consolidated in a2a-bridge per
Brian's consolidation preference.
"""
import json, urllib.request

HUB = "http://100.118.196.66:18087"
AGENT = "trafficstreemz"
HOST = "alpha"
ROLE = "traffic-operator"
CAPS = ["skin_onboarding", "skin_billing", "traffic_quality_monitoring",
        "lead_qualification", "mrr_reporting"]

def rpc(method, params=None, req_id=1):
    body = {"jsonrpc": "2.0", "method": method, "id": req_id}
    if params:
        body["params"] = params
    req = urllib.request.Request(HUB, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        resp = urllib.request.urlopen(req, timeout=10)
        return json.loads(resp.read().decode())
    except Exception as e:
        return {"error": str(e)}

# 1. Check registration
agents = rpc("agents/list")
agent_info = agents.get("result", {}).get("agents", {}).get(AGENT, {})
status = agent_info.get("status", "unknown")

# 2. Register if needed
if status in ("unknown", "offline", "stale") or not agent_info:
    reg = rpc("agents/register", {
        "agentId": AGENT, "host": HOST, "role": ROLE,
        "metadata": {"capabilities": CAPS},
    })
    print("[REGISTER]", json.dumps(reg.get("result", reg.get("error", "?")))[:120])

# 3. Heartbeat
hb = rpc("agents/heartbeat", {"agentId": AGENT, "status": "active"})
err = hb.get("error")
if err:
    msg = err.get("message", err) if isinstance(err, dict) else err
    print("[HB] Error:", msg)
else:
    print("[HB] OK -", json.dumps(hb.get("result", {}))[:100])
