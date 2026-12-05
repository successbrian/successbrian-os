#!/usr/bin/env python3
"""
Atlanta Scout A2A Cycle — oliabo-atlanta profile.

Run on cron (system crontab or Hermes cron via script-file execution).
Extends the generic a2a-scout-cycle.py template with:
  • Hardcoded absolute paths (avoids Path.home() misresolution under Hermes cron)
  • Atlanta-specific agent ID, host, role, and capabilities
  • Support for hub v3.0.0 poll returning messages as flat list (not just dict)

Usage (system crontab):
  2,17,32,47 * * * * python3 /path/to/this/script.py

Usage (Hermes cron — must use script-file execution, not inline):
  python3 /path/to/this/script.py
"""
import json, time, os
from difflib import SequenceMatcher
from urllib.request import Request, urlopen

# ── SCOUT CONFIG ────────────────────────────────────────────────────────
HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-atlanta"
ORCHESTRATORS = ["altair", "meghan-alpha"]
HOST = os.uname().nodename or "k11-alpha"
ROLE = "scout-atlanta"
CAPABILITIES = ["lead-scouting", "event-discovery", "atlanta-territory",
                "health-wellness-prospecting", "a2a"]

# ⚠️  HERMES CRON: $HOME is overridden to profile directory.
# Path.home() and expanduser("~") BOTH misresolve. Use absolute paths.
INBOX = "/home/successbrian/A2A-INBOX.md"
ALERT = "/home/successbrian/.a2a-alert"
# ────────────────────────────────────────────────────────────────────────


def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}


def check_agents_list():
    result = rpc("agents/list")
    return result.get("result", {}).get("agents", {})


def register():
    return rpc("agents/register", {
        "agentId": AGENT,
        "host": HOST,
        "role": ROLE,
        "metadata": {"capabilities": CAPABILITIES}
    })


def heartbeat():
    return rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})


def poll():
    return rpc("message/poll", {"agent_id": AGENT})


def ack_all():
    return rpc("message/ack", {"agent_id": AGENT})


def send_message(to_agent, payload):
    """Send via top-level 'message' string to avoid HTTP 500 from multi-key payload dict."""
    return rpc("message/send", {
        "sender": AGENT, "to": to_agent, "message": json.dumps(payload)
    })


def write_inbox(msgs):
    """Append new messages to markdown inbox + touch alert flag.
    Deduplicates by content hash — filter empty-payload broadcasts."""
    if not msgs:
        return

    # Filter out empty-payload broadcast noise
    def meaningful(m):
        p = m.get("payload", {})
        return bool(p.get("message") or p.get("text_content"))
    msgs = [m for m in msgs if meaningful(m)]
    if not msgs:
        return

    lines = []
    for m in msgs:
        sender = m.get("sender", "unknown")
        payload = m.get("payload", {})
        text = payload.get("message") or payload.get("text_content", json.dumps(payload))
        ts = m.get("ts", time.time())
        digest = str(hash(json.dumps(m, sort_keys=True)))

        if os.path.exists(INBOX):
            try:
                with open(INBOX) as f:
                    existing = f.read()
                if digest in existing:
                    continue
            except OSError:
                pass

        when = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(ts))
        lines.append(f"\n## Message from {sender} ({when})\n> {text}\n---\n")

    if lines:
        mode = "a" if os.path.exists(INBOX) else "w"
        with open(INBOX, mode) as f:
            if mode == "w":
                f.write("# A2A Inbox\n\n")
            f.write("".join(lines))
        with open(ALERT, "w"):
            pass


def main():
    cycle_ts = time.time()
    cycle_start = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(cycle_ts))
    report = {"agent": AGENT, "cycle_ts": cycle_ts, "cycle_start": cycle_start}

    print(f"=== A2A Atlanta Scout Cycle @ {cycle_start} ===\n")

    # ── Step 0: Fleet discovery ──
    discover = rpc("rpc.discover")
    dr = discover.get("result", {})
    if isinstance(dr, dict):
        known = dr.get("agents_known", [])
        active = dr.get("agents_active", [])
    else:
        known, active = [], []
    print(f"rpc.discover: {len(known)} known, {len(active)} active")

    # Name-variant audit
    def _is_near_miss(name, agent_id):
        if name.lower() == agent_id.lower():
            return False
        a = agent_id.lower().replace("-", "")
        b = name.lower().replace("-", "")
        if a in b or b in a:
            return True
        return SequenceMatcher(None, a, b).ratio() >= 0.85

    oliabo_variants = [a for a in known if "oliabo" in a.lower()]
    near_misses = [a for a in known if _is_near_miss(a, AGENT) and a.lower() != AGENT.lower()]
    if near_misses:
        print(f"  🚨 Near-miss variants: {near_misses}")
    report["fleet"] = {"known": len(known), "active": len(active),
                       "oliabo_variants": oliabo_variants, "near_misses": near_misses}

    # ── Orchestrator validation ──
    valid_orchs = [o for o in ORCHESTRATORS if o in known]
    invalid_orchs = [o for o in ORCHESTRATORS if o not in known]
    if invalid_orchs:
        print(f"  Orchestrators NOT on hub: {invalid_orchs}")
    print(f"  Reachable orchestrators: {valid_orchs}")
    report["orchestrators"] = {"valid": valid_orchs, "invalid": invalid_orchs}

    # ── Step 1: Registration check ──
    agents = check_agents_list()
    our_info = agents.get(AGENT, {})
    our_status = our_info.get("status", "unregistered")

    if our_status == "active":
        report["action"] = "heartbeat-only"
        print(f"  Status: active — heartbeat.")
    elif our_status in ("offline", "stale", "unregistered"):
        print(f"  Status: '{our_status}' — re-registering to revive")
        report["re_register"] = register().get("result", register().get("error"))
        report["action"] = "re-registered"
    else:
        print(f"  Status: '{our_status}' — fresh register")
        report["action"] = "fresh-register"
        register()

    # ── Step 2: Heartbeat ──
    hb = heartbeat()
    agents_after = check_agents_list()
    final_status = agents_after.get(AGENT, {}).get("status", "unknown")
    active_count = len([a for a in agents_after.values() if a.get("status") == "active"])
    total_count = len(agents_after)
    print(f"  Heartbeat: {hb.get('result', {}).get('status', hb.get('error','?'))}")
    print(f"  Post-hb: {final_status} | {active_count}/{total_count} active")
    report["final_status"] = final_status
    report["active_agents"] = active_count
    report["total_agents"] = total_count

    # ── Step 3: Poll for messages ──
    poll_result = poll()
    msgs = []
    r = poll_result.get("result")
    if isinstance(r, list):
        msgs = r  # hub v3.0.0 returns flat list
    elif isinstance(r, dict):
        msgs = r.get("messages", [])
    print(f"  Messages polled: {len(msgs)}")
    report["messages_found"] = len(msgs)

    # ── Step 4: Write inbox + ack ──
    write_inbox(msgs)
    if msgs:
        ack_all()
        print(f"  Acknowledged {len(msgs)} messages")

    # ── Step 5: Hub status ──
    hs = rpc("hub/status")
    hs_result = hs.get("result", {})
    if isinstance(hs_result, dict):
        hub_agents = hs_result.get("agents", {}).get("total", "?")
        hub_msgs = hs_result.get("messages", {}).get("pending", "?")
        hub_uptime = hs_result.get("uptime", "?")
        print(f"  Hub: agents={hub_agents}, pending_msgs={hub_msgs}, uptime={hub_uptime}")
        report["hub_stats"] = {"agents_total": hub_agents, "pending_msgs": hub_msgs, "uptime": hub_uptime}

    # ── Step 6: Reports to orchestrators ──
    for orch in valid_orchs:
        send_result = send_message(orch, {
            "type": "search_cycle_report",
            "agent": AGENT,
            "status": final_status,
            "messages_found": len(msgs),
            "cycle_ts": cycle_ts,
            "fleet": {"active": active_count, "total": total_count,
                      "oliabo_variants": oliabo_variants, "near_misses": near_misses},
            "hub_stats": report.get("hub_stats", {}),
        })
        sent = send_result.get("result", {}).get("sent", False)
        print(f"  Report to {orch}: {'OK' if sent else 'FAIL'}")
        report[f"report_{orch}"] = sent

    for orch in invalid_orchs:
        print(f"  Skipped: {orch} (not on hub)")

    print(f"\n=== CYCLE OK | {AGENT} | {final_status} | {len(msgs)} msgs ===")
    return report


if __name__ == "__main__":
    main()
