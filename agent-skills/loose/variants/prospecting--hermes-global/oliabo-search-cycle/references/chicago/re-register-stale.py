#!/usr/bin/env python3
"""Re-register stale agent and heartbeat to active status.

Run after chicago-scout-cycle.py when the cycle report shows
status='stale'. The cycle script's check_registration() uses
AGENT in known (rpc.discover) which passes for stale-registered
agents, so the script skips re-registration. This script forces
full re-registration + heartbeat regardless of current status.

Usage:
    python3 /home/successbrian/.hermes/profiles/oliabo-chicago/scripts/re-register-stale.py

Expected output on success:
    Status: active
    Last heartbeat: <timestamp>
"""
import json
from urllib.request import Request, urlopen

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-chicago"
SCRIPT_DIR = "/home/successbrian/.hermes/profiles/oliabo-chicago/scripts"


def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=15) as resp:
        return json.loads(resp.read())


def main():
    # Step 1: Re-register (idempotent)
    print("=== Re-registering agent ===")
    reg = rpc("agents/register", {
        "agentId": AGENT,
        "host": "k11-alpha",
        "role": "scout",
        "metadata": {
            "city": "Chicago",
            "pipeline": "oliabo_chicago",
            "version": "1.40.0"
        }
    })
    registered = reg.get("result", {}).get("registered", "?")
    print(f"Registered: {registered}")

    # Step 2: Heartbeat with status=active (spurious -32004 error expected)
    hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    hb_error = hb.get("error", {}).get("code")
    if hb_error == -32004:
        print("Heartbeat: saved (spurious -32004 error — expected)")

    # Step 3: Verify
    agents_resp = rpc("agents/list")
    agents = agents_resp.get("result", {}).get("agents", {})
    my_info = agents.get(AGENT, {})
    status = my_info.get("status", "unknown")
    last_hb = my_info.get("last_heartbeat", "unknown")

    print(f"\nStatus: {status}")
    print(f"Last heartbeat: {last_hb}")
    print(f"Result: {'✅ ACTIVE' if status == 'active' else '❌ ' + status}")

    return status == "active"


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
