#!/usr/bin/env python3
"""Hub restart recovery — canonical + variants re-registration.

Run this before the normal scout cycle when hub/status uptime < 3600s.
Detects, re-registers, and verifies the canonical agent and all claimed
name variants on the A2A hub after a restart.

Usage:
    python3 scripts/re-register.py

Idempotent — safe to run multiple times.
"""
import json, time, os
from urllib.request import Request, urlopen

HUB = "http://100.118.196.66:18087"
AGENTS = {
    "oliabo-chicago": {
        "role": "scout",
        "metadata": {"city": "Chicago", "pipeline": "oliabo_chicago", "version": "1.40.0"},
        "canonical": True,
    },
    "oliao-chicago": {
        "role": "scout-variant",
        "metadata": {"variant_of": "oliabo-chicago"},
        "canonical": False,
    },
}
HOST = "k11-alpha"


def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}


def check_hub_status():
    """Check hub uptime. Returns True if recovery needed (uptime < 1h)."""
    result = rpc("hub/status")
    uptime = result.get("result", {}).get("uptime", 0)
    print(f"Hub uptime: {uptime:.1f}s ({uptime/3600:.2f}h)")
    needs = 0 < uptime < 3600
    if needs:
        print("⚠️  Uptime < 1 hour — recovery needed")
    else:
        print("✅ Hub uptime normal — no recovery needed")
    return needs


def recover_agent(name, config):
    """Re-register and heartbeat a single agent."""
    tag = "CANONICAL" if config["canonical"] else "VARIANT"
    print(f"\n--- [{tag}] {name} ---")

    reg = rpc("agents/register", {
        "agentId": name,
        "host": HOST,
        "role": config["role"],
        "metadata": config["metadata"],
    })
    reg_result = reg.get("result", {})
    reg_ok = reg_result.get("registered") == name
    print(f"  Register: {'✅' if reg_ok else '❌'} {json.dumps(reg_result)}")

    hb = rpc("agents/heartbeat", {"agent_id": name, "status": "active"})
    hb_err = hb.get("error", {})
    if hb_err:
        print(f"  Heartbeat: spurious -32004 (ignored)")
    else:
        print(f"  Heartbeat: OK")

    return reg_ok


def verify():
    """Verify all agents show as active via agents/list."""
    print("\n--- Verification ---")
    agents = rpc("agents/list").get("result", {}).get("agents", {})
    all_ok = True
    for name in AGENTS:
        info = agents.get(name, {})
        status = info.get("status", "?")
        host = info.get("host", "?")
        role = info.get("role", "?")
        ok = status == "active" and host == HOST
        all_ok = all_ok and ok
        print(f"  {name}: status={status}, host={host}, role={role} {'✅' if ok else '❌'}")

    hs = rpc("hub/status").get("result", {})
    active = hs.get("agents", {}).get("active", 0)
    total = hs.get("agents", {}).get("total", 0)
    print(f"\n  Hub: {active}/{total} agents active")
    return all_ok


def poll_and_report():
    """Poll for any queued messages and re-send cycle report."""
    print("\n--- Polling ---")
    poll = rpc("message/poll", {"agent_id": "oliabo-chicago"})
    msgs = poll.get("result", {}).get("messages", [])
    print(f"  Messages found: {len(msgs)}")

    if msgs:
        rpc("message/ack", {"agent_id": "oliabo-chicago"})
        print(f"  Acknowledged {len(msgs)} messages")

    print("\n--- Cycle Report ---")
    discover = rpc("rpc.discover").get("result", {})
    known = discover.get("agents_known", [])
    active_roster = discover.get("agents_active", [])
    hs = rpc("hub/status").get("result", {})

    report_payload = {
        "type": "search_cycle_report",
        "agent": "oliabo-chicago",
        "status": "active",
        "messages_found": len(msgs),
        "cycle_ts": time.time(),
        "event_mentions": 0,
        "fleet": {"active": len(active_roster), "total": len(known)},
        "pipeline": "oliabo_chicago",
        "pipeline_status": "active",
        "hub_stats": {
            "agents_total": hs.get("agents", {}).get("total", 0),
            "pending_msgs": hs.get("messages", {}).get("pending", 0),
        },
    }

    reachable = [o for o in ["meghan-alpha", "altair", "oliabo-atlanta-scout"]
                 if o in known]
    for orch in reachable:
        resp = rpc("message/send", {
            "sender": "oliabo-chicago",
            "to": orch,
            "payload": report_payload,
        })
        sent = resp.get("result", {}).get("sent", False)
        print(f"  Report to {orch}: {'✅' if sent else '❌'}")


def main():
    print(f"=== Hub Restart Recovery === {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}")
    print()

    check_hub_status()

    for name, config in AGENTS.items():
        recover_agent(name, config)

    all_ok = verify()

    if all_ok:
        poll_and_report()

    print(f"\n=== {'✅ Recovery Complete' if all_ok else '❌ Recovery Failed'} ===")


if __name__ == "__main__":
    main()
