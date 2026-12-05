#!/usr/bin/env python3
"""
Post-cycle verification script for Oliabo city scouts.

Run IMMEDIATELY after the main cycle script to catch messages that arrived
during the cycle's processing time. The A2A hub delivers empty-payload
broadcasts at ~2-3 per minute — a single poll/ack cycle misses these.

Usage:
  python3 /path/to/post-cycle-verify.py [--agent AGENT] [--hub URL]

Defaults:
  AGENT = oliabo-atlanta
  HUB   = http://100.118.196.66:18087
"""
import json, sys, os
from urllib.request import Request, urlopen

DEFAULT_HUB = "http://100.118.196.66:18087"
DEFAULT_AGENT = "oliabo-atlanta"

def rpc(hub, method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(hub, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

def main():
    hub = os.environ.get("A2A_HUB", DEFAULT_HUB)
    agent = os.environ.get("A2A_AGENT", DEFAULT_AGENT)

    # Override from CLI args
    args = sys.argv[1:]
    for i in range(0, len(args), 2):
        if args[i] in ("--agent", "-a") and i+1 < len(args):
            agent = args[i+1]
        elif args[i] in ("--hub", "-u") and i+1 < len(args):
            hub = args[i+1]

    print(f"Post-cycle verify: {agent} @ {hub}")

    # 1. Heartbeat
    hb = rpc(hub, "agents/heartbeat", {"agent_id": agent, "status": "active"})
    hb_err = hb.get("error", {}).get("message", "ok")
    print(f"  HB: {hb_err}")

    # 2. Re-poll
    p = rpc(hub, "message/poll", {"agent_id": agent})
    r = p.get("result", {})
    msgs = r if isinstance(r, list) else r.get("messages", [])
    print(f"  Messages: {len(msgs)}")
    if msgs:
        meaningful = [m for m in msgs if m.get("payload", {}).get("message") or m.get("payload", {}).get("text_content")]
        noise = [m for m in msgs if not (m.get("payload", {}).get("message") or m.get("payload", {}).get("text_content"))]
        if meaningful:
            for m in meaningful:
                sender = m.get("sender", "?")
                print(f"    📨 From {sender}: {json.dumps(m.get('payload',{}))[:120]}")
        if noise:
            print(f"    📻 Empty broadcasts: {len(noise)}")
        rpc(hub, "message/ack", {"agent_id": agent})
        print(f"  Acked {len(msgs)} ✅")

    # 3. Agent status
    al = rpc(hub, "agents/list").get("result", {})
    am = al.get("agents", al) if isinstance(al, dict) else {}
    my = am.get(agent, {})
    if isinstance(my, dict):
        status = my.get("status", "unknown")
        print(f"  Status: {status}")
        active = sum(1 for a in am.values() if isinstance(a, dict) and a.get("status") == "active")
        total = len(am)
        print(f"  Fleet: {active}/{total} active")
        return 0 if status == "active" else 1
    return 1

if __name__ == "__main__":
    sys.exit(main())
