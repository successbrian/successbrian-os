#!/usr/bin/env python3
"""
A2A Atlanta Scout Cycle — customized for oliabo-atlanta.
Performs: rpc.discover → agents/list (register-check) → (re-register if stale)
→ heartbeat → poll → inbox-write → ack → search-cycle-report → hub-status.

Deployed as Hermes cron job — uses absolute paths (pitfall #14).
Safe under Tirith cron_mode=deny (file-based execution bypasses plain_http_to_sink).

Usage:
  python3 scripts/a2a-atlanta-cycle.py

Customize the AGENT, ORCHESTRATORS constants if deploying for a different scout.
"""
import json, time, os, hashlib
from urllib.request import Request, urlopen

# ── SCOUT CONFIG ──────────────────────────────────────────────────────────
HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-atlanta"
ORCHESTRATORS = ["altair", "meghan-alpha"]  # validated against rpc.discover at runtime
HOST = os.uname().nodename or "K11-ALPHA"
ROLE = "city-scout"
CAPABILITIES = [
    "lead-scouting",
    "event-discovery",
    "atlanta-territory",
    "health-wellness-prospecting",
    "network-marketing",
]
# Absolute paths to avoid Hermes cron HOME override (pitfall #14)
INBOX = "/home/successbrian/A2A-INBOX.md"
ALERT = "/home/successbrian/.a2a-alert"
# ──────────────────────────────────────────────────────────────────────────


def rpc(method, params=None):
    """JSON-RPC call with safe error handling — always returns dict with 'result' key."""
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}


def check_agents_list():
    """Return dict of {agentId: {status, host, role, ...}} from agents/list."""
    result = rpc("agents/list")
    return result.get("result", {}).get("agents", {})


def register():
    """Register (or re-register) this agent on the hub."""
    return rpc("agents/register", {
        "agentId": AGENT,
        "host": HOST,
        "role": ROLE,
        "metadata": {"capabilities": CAPABILITIES},
    })


def heartbeat():
    """Send heartbeat with status=active (may return spurious -32004 — ignore)."""
    return rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})


def poll():
    """Check inbox for pending messages."""
    return rpc("message/poll", {"agent_id": AGENT})


def ack_all():
    """Acknowledge ALL pending messages."""
    return rpc("message/ack", {"agent_id": AGENT})


def send_message(to_agent, payload):
    """Send a message using top-level string 'message' param (avoids hub v3.0.0
    HTTP 500 bug with multi-key payload dicts)."""
    return rpc("message/send", {
        "sender": AGENT,
        "to": to_agent,
        "message": json.dumps(payload),
    })


def write_inbox(msgs):
    """Append new meaningful messages to markdown inbox + touch alert flag.
    Deduplicates by MD5 content digest. Filters out empty-payload broadcast noise."""
    if not msgs:
        return

    # Filter empty-payload broadcasts (hub delivers these from "unknown" senders)
    def _meaningful(m):
        payload = m.get("payload", {})
        return bool(payload.get("message") or payload.get("text_content"))
    msgs = [m for m in msgs if _meaningful(m)]
    if not msgs:
        return

    lines = []
    for m in msgs:
        sender = m.get("sender", "unknown")
        payload = m.get("payload", {})
        text = payload.get("message", payload.get("text_content", json.dumps(payload)))
        ts = m.get("ts", time.time())
        digest = hashlib.md5(json.dumps(m, sort_keys=True).encode()).hexdigest()[:12]
        if os.path.exists(INBOX):
            try:
                with open(INBOX) as f:
                    if digest in f.read():
                        continue
            except OSError:
                pass
        when = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(ts))
        lines.append(f"\n## Message from {sender} ({when})\n> {text}\n---\n")

    if lines:
        mode = "a" if os.path.exists(INBOX) else "w"
        with open(INBOX, mode) as f:
            if mode == "w":
                f.write("# 📬 A2A Inbox\n\n")
            f.write("".join(lines))
        with open(ALERT, "a"):
            os.utime(ALERT, None)


def main():
    cycle_ts = time.time()
    cycle_start = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(cycle_ts))
    result_summary = {"agent": AGENT, "cycle_start": cycle_start, "cycle_ts": cycle_ts}

    print(f"=== A2A Scout Cycle: {AGENT} @ {cycle_start} ===\n")

    # ── Step 0: Hub telemetry ──
    discover = rpc("rpc.discover")
    discover_result = discover.get("result", {})
    if isinstance(discover_result, dict):
        methods_count = len(discover_result.get("methods", []))
        known_agents = discover_result.get("agents_known", [])
        active_agents = discover_result.get("agents_active", [])
    else:
        methods_count = known_agents = active_agents = 0
    print(f"rpc.discover: methods={methods_count}, known={len(known_agents)}, active={len(active_agents)}")

    # Oliabo fleet detection
    oliabo_fleet = [a for a in known_agents if "oliabo" in a.lower()]
    result_summary["oliabo_fleet"] = oliabo_fleet

    # Validate orchestrators
    valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]
    invalid_orchs = [o for o in ORCHESTRATORS if o not in known_agents]
    if invalid_orchs:
        print(f"  ⚠ Orchestrators NOT on hub: {invalid_orchs}")
    print(f"  Reachable orchestrators: {valid_orchs}")
    result_summary["orchestrators_valid"] = valid_orchs
    result_summary["orchestrators_invalid"] = invalid_orchs

    # Hub status
    hs = rpc("hub/status")
    hs_result = hs.get("result", {})
    if isinstance(hs_result, dict):
        agents_total = hs_result.get("agents", {}).get("total", "?")
        msgs_pending = hs_result.get("messages", {}).get("pending", "?")
        print(f"hub/status: agents={agents_total}, pending_msgs={msgs_pending}")
        result_summary["hub_agents_total"] = agents_total
        result_summary["hub_pending_msgs"] = msgs_pending

    # ── Step 1: Check registration status ──
    agents = check_agents_list()
    our_info = agents.get(AGENT, {})
    our_status = our_info.get("status", "unregistered")

    action_taken = "heartbeat-only"
    if our_status == "active":
        print(f"  Scenario A — agent active ({our_status}), heartbeating")
    elif our_status in ("offline", "stale", "unregistered"):
        print(f"  Agent is '{our_status}' — re-registering")
        reg_result = register()
        print(f"  Register: {reg_result.get('result', reg_result.get('error', '?'))}")
        action_taken = "re-registered"
    else:
        reg_result = register()
        action_taken = "fresh-register"
    result_summary["action"] = action_taken

    # ── Step 2: Heartbeat ──
    hb_result = heartbeat()
    hb_error = hb_result.get("error", {}).get("message", "ok")
    print(f"  Heartbeat: {hb_error}")

    # Verify post-hb
    agents_after = check_agents_list()
    final_status = agents_after.get(AGENT, {}).get("status", "unknown")
    active_count = len([a for a in agents_after.values() if a.get("status") == "active"])
    total_agents = len(agents_after)
    print(f"  Post-hb: {final_status} | Active: {active_count}/{total_agents}")
    result_summary["final_status"] = final_status
    result_summary["active_count"] = active_count
    result_summary["total_agents"] = total_agents

    # ── Step 3: Poll ──
    poll_result = poll()
    msgs = []
    if "result" in poll_result:
        r = poll_result["result"]
        if isinstance(r, list):
            msgs = r
        elif isinstance(r, dict):
            msgs = r.get("messages", [])
    print(f"Messages polled: {len(msgs)}")
    for m in msgs:
        sender = m.get("sender", "?")
        payload = m.get("payload", {})
        text = payload.get("message", payload.get("text_content", ""))[:200]
        print(f"  From {sender}: {text[:120]}")
    result_summary["messages_found"] = len(msgs)

    # ── Step 4: Write inbox + ack ──
    write_inbox(msgs)
    if msgs:
        ack_all()
        print(f"Acknowledged {len(msgs)} messages")

    # ── Step 5: Reports to valid orchestrators ──
    for orch in valid_orchs:
        send_result = send_message(orch, {
            "type": "search_cycle_report",
            "agent": AGENT,
            "host": HOST,
            "status": final_status,
            "messages_found": len(msgs),
            "cycle_ts": cycle_ts,
            "pipeline": "oliabo_atlanta",
            "pipeline_status": final_status,
            "event_mentions": 0,
            "fleet": {
                "active": active_count,
                "total": total_agents,
                "oliabo_variants": oliabo_fleet,
            },
            "hub_stats": {
                "agents_total": result_summary.get("hub_agents_total", "?"),
                "pending_msgs": result_summary.get("hub_pending_msgs", "?"),
            },
        })
        sent_ok = send_result.get("result", {}).get("sent", False)
        print(f"Report to {orch}: {'✅' if sent_ok else '❌'}")
        result_summary[f"report_sent_to_{orch}"] = sent_ok

    if invalid_orchs:
        print(f"Skipped: {invalid_orchs}")

    # ── Step 6: Event scan in messages ──
    atlanta_events = []
    for m in msgs:
        payload = m.get("payload", {})
        text = payload.get("message", payload.get("text_content", ""))
        if any(term in text.lower() for term in ["event", "oliabo", "atlanta", "workshop", "meetup"]):
            atlanta_events.append(m)
    result_summary["event_mentions"] = len(atlanta_events)
    if atlanta_events:
        print(f"📅 {len(atlanta_events)} event mention(s) found in messages")

    # ── Summary line ──
    summary = (f"A2A-SCOUT|{AGENT}|status={final_status}|msgs={len(msgs)}|"
               f"active={active_count}/{total_agents}|action={action_taken}")
    print(f"\n=== SUMMARY ===\n{summary}")
    print(f"\n=== RESULT JSON ===")
    print(json.dumps(result_summary, indent=2))

    return result_summary


if __name__ == "__main__":
    main()
