#!/usr/bin/env python3
"""
A2A Scout Cycle — reusable template for city-scout agents.
Performs: register-check → (re-register if stale) → heartbeat → poll → 
inbox-write → ack → search-cycle-report → hub-status.

Usage:
  python3 scripts/a2a-scout-cycle.py

Customize the AGENT, ORCHESTRATORS, HOST, ROLE, and CAPABILITIES constants
for each scout agent. The script is idempotent — safe to run on cron every 2min.

"""
import json, time, os, hashlib
from difflib import SequenceMatcher
from urllib.request import Request, urlopen

# ── SCOUT CONFIG — CUSTOMIZE PER AGENT ──────────────────────────────────
HUB = \"http://100.118.196.66:18087\"
AGENT = \"oliabo-chicago\"       # ← change per agent
ORCHESTRATORS = [\"altair\", \"meghan-alpha\"]  # orchestrators — validated against rpc.discover at runtime
HOST = os.uname().nodename or \"unknown\"
ROLE = \"city-scout\"
CAPABILITIES = [\"lead-scouting\", \"event-discovery\", \"chicago-territory\", \"health-wellness-prospecting\"]
# ────────────────────────────────────────────────────────────────────────

def rpc(method, params=None):
    body = json.dumps({\"jsonrpc\": \"2.0\", \"method\": method,\n                       \"params\": params or {}, \"id\": 1}).encode()
    req = Request(HUB, data=body, headers={\"Content-Type\": \"application/json\"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {\"error\": str(e), \"result\": {}}

def check_agents_list():
    \"\"\"Check all registered agents and their statuses.\"\"\"
    result = rpc(\"agents/list\")
    return result.get(\"result\", {}).get(\"agents\", {})

def register():
    \"\"\"Register this agent on the hub.\"\"\"
    return rpc(\"agents/register\", {\n        \"agentId\": AGENT,\n        \"host\": HOST,\n        \"role\": ROLE,\n        \"metadata\": {\"capabilities\": CAPABILITIES}\n    })

def heartbeat():
    \"\"\"Send heartbeat with status=active.\"\"\"
    return rpc(\"agents/heartbeat\", {\"agent_id\": AGENT, \"status\": \"active\"})

def poll():
    \"\"\"Check for pending messages.\"\"\"
    return rpc(\"message/poll\", {\"agent_id\": AGENT})

def ack_all():
    \"\"\"Acknowledge ALL pending messages.\"\"\"
    return rpc(\"message/ack\", {\"agent_id\": AGENT})

def send_message(to_agent, payload):
    \"\"\"Send a message to another agent using 'message' string field.

    WARNING: DO NOT use 'payload' (dict) — that causes HTTP 500 on this hub v3.0.0.
    Use 'message' (string) with json.dumps() instead.
    Also works for broadcast with same caveat: may still return sent=false.
    \"\"\"
    return rpc(\"message/send\", {\"from\": AGENT, \"to\": to_agent, \"message\": json.dumps(payload)})

def meaningful_msg(m):
    \"\"\"Filter out empty-payload broadcasts (Pitfall #20).\"\"\"
    payload = m.get(\"payload\", {})
    return bool(payload.get(\"message\") or payload.get(\"text_content\"))

def is_near_miss(name, agent_id):
    \"\"\"Fuzzy check for typo variants using SequenceMatcher >= 0.85.\"\"\"
    if name.lower() == agent_id.lower():
        return False
    a = agent_id.lower().replace(\"-\", \"\")
    b = name.lower().replace(\"-\", \"\")
    if a in b or b in a:
        return True
    return SequenceMatcher(None, a, b).ratio() >= 0.85

def write_inbox(msgs):
    \"\"\"Append new messages to markdown inbox + touch alert flag.
    Deduplicates by MD5 content digest.
    \"\"\"
    if not msgs:
        return
    lines = []
    for m in msgs:
        sender = m.get(\"sender\", \"unknown\")
        payload = m.get(\"payload\", {})
        text = payload.get(\"message\", json.dumps(payload))
        ts = m.get(\"ts\", time.time())
        digest = hashlib.md5(json.dumps(m, sort_keys=True).encode()).hexdigest()[:12]
        if os.path.exists(INBOX):
            try:
                with open(INBOX) as f:
                    if digest in f.read():
                        continue
            except OSError:
                pass
        when = time.strftime(\"%Y-%m-%d %H:%M UTC\", time.gmtime(ts))
        lines.append(f\"\\n## Message from {sender} ({when})\\n> {text}\\n---\\n\")
    if lines:
        mode = \"a\" if os.path.exists(INBOX) else \"w\"
        with open(INBOX, mode) as f:
            if mode == \"w\":
                f.write(\"# 📬 A2A Inbox\\n\\n\")
            f.write(\"\".join(lines))
        with open(ALERT, \"a\"):
            os.utime(ALERT, None)

def main():
    cycle_ts = time.time()
    cycle_start = time.strftime(\"%Y-%m-%d %H:%M:%S UTC\", time.gmtime(cycle_ts))
    report = {\"agent\": AGENT, \"cycle_ts\": cycle_ts, \"cycle_start\": cycle_start}

    print(f\"=== A2A Scout Cycle: {AGENT} @ {cycle_start} ===\\n\")

    # ── Step 0a: Hub telemetry ──
    discover = rpc(\"rpc.discover\")
    discover_result = discover.get(\"result\", {})
    if isinstance(discover_result, dict):
        methods_count = len(discover_result.get(\"methods\", []))
        known_agents = discover_result.get(\"agents_known\", [])
        active_agents = discover_result.get(\"agents_active\", [])
    else:
        methods_count = 0
        known_agents = []
        active_agents = []
    print(f\"rpc.discover: methods={methods_count}, known={len(known_agents)}, active={len(active_agents)}\")

    # Compute name_variants here — needed for near_miss check below
    name_variants = [a for a in known_agents if \"oliabo\" in a.lower()]

    # Validate orchestrators — prune non-existent IDs
    valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]
    invalid_orchs = [o for o in ORCHESTRATORS if o not in known_agents]
    if invalid_orchs:
        print(f\"  ⚠️  Orchestrators NOT found on hub: {invalid_orchs}\")
        print(f\"     These will be skipped (they don't exist on this hub instance).\")
    print(f\"  Reachable orchestrators: {valid_orchs}\")
    report[\"orchestrators_validated\"] = {\n        \"valid\": valid_orchs,\n        \"invalid\": invalid_orchs,\n    }
    # NOTE: Substring checks miss variants with character insertions
    # (e.g., 'oliabo' vs 'olliabo'). Use SequenceMatcher fuzzy ratio instead.
    def _is_near_miss(name, agent_id):
        if name.lower() == agent_id.lower():
            return False
        a = agent_id.lower().replace(\"-\", \"\")
        b = name.lower().replace(\"-\", \"\")
        if a in b or b in a:
            return True
        return SequenceMatcher(None, a, b).ratio() >= 0.85

    # Filter: exclude OWNED variants (claimed via CLAIMED_VARIANTS or variant_of metadata).
    # Without this filter, your own variants get flagged as threats to orchestrators.
    CLAIMED_IDS = set()  # populate with your claimed variant IDs
    known_variants_set = set(v.lower() for v in name_variants)

    near_misses = [v for v in known_variants_set if _is_near_miss(v, AGENT) and v not in CLAIMED_IDS]
    # Convert back to original casing from known_agents
    near_misses = [a for a in known_agents if a.lower() in near_misses]

    if near_misses:
        print(f\"🚨 CRITICAL name variant(s) found: {near_misses}\")
        # Flag to orchestrators immediately
        for orch in ORCHESTRATORS:
            send_message(orch, {\n                \"type\": \"name_variant_alert\",\n                \"agent\": AGENT,\n                \"near_misses\": near_misses,\n                \"cycle_ts\": cycle_ts\n            })
    if name_variants:
        print(f\"  Oliabo fleet variants: {len(name_variants)} total, \"\n              f\"{'🚨' if near_misses else '✅'} no near-miss variants\")
    report[\"fleet\"] = {\n        \"known_count\": len(known_agents),\n        \"active_count\": len(active_agents),\n        \"oliabo_variants\": name_variants,\n        \"near_miss_variants\": report.get(\"fleet\", {}).get(\"near_miss_variants\", []),\n    }

    hs = rpc(\"hub/status\")
    hs_result = hs.get(\"result\", {})
    if isinstance(hs_result, dict):
        agents_total = hs_result.get(\"agents\", {}).get(\"total\", \"?\")
        msgs_pending = hs_result.get(\"messages\", {}).get(\"pending\", \"?\")
        print(f\"hub/status: agents={agents_total}, pending_msgs={msgs_pending}\")
        report[\"hub_stats\"] = {\"agents_total\": agents_total, \"pending_msgs\": msgs_pending}

    # Step 1: Check registration status — including Pitfall #22 hijacking
    agents = check_agents_list()
    our_info = agents.get(AGENT, {})
    our_status = our_info.get(\"status\", \"unregistered\")
    our_host = our_info.get(\"host\", \"none\")
    our_role = our_info.get(\"role\", \"none\")

    # Check if canonical ID was hijacked by another scout's variant system (Pitfall #22)
    id_hijacked = (our_status == \"active\" and\n                   (our_host != HOST or our_role != ROLE))

    if id_hijacked:
        print(f\"⚠️  Canonical ID hijacked! host={our_host}, role={our_role} — re-registering\")
        reg_result = register()
        report[\"re_register_result\"] = reg_result.get(\"result\", reg_result.get(\"error\"))\n        report[\"action\"] = \"reclaimed-hijacked-id\"\n    elif our_status == \"active\":\n        report[\"action\"] = \"heartbeat-only\"\n        print(\"  Scenario A — agent active, sending heartbeat\")\n    elif our_status in (\"offline\", \"stale\", \"unregistered\"):\n        print(f\"  Agent is '{our_status}' — re-registering to revive\")\n        reg_result = register()\n        report[\"re_register_result\"] = reg_result.get(\"result\", reg_result.get(\"error\"))\n        report[\"action\"] = \"re-registered\"\n    else:\n        reg_result = register()\n        report[\"action\"] = \"fresh-register\"\n\n    # Step 2: Heartbeat\n    hb_result = heartbeat()\n    report[\"heartbeat_error\"] = hb_result.get(\"error\", {}).get(\"message\", \"ok\")\n    agents_after = check_agents_list()\n    report[\"final_status\"] = agents_after.get(AGENT, {}).get(\"status\", \"unknown\")\n    report[\"active_agents_count\"] = len([a for a in agents_after.values()\n                                         if a.get(\"status\") == \"active\"])\n    report[\"total_agents\"] = len(agents_after)\n    print(f\"Post-hb status: {report['final_status']} | \"\n          f\"Active: {report['active_agents_count']}/{report['total_agents']}\")\n\n    # Step 3: Poll for messages — filter empty broadcasts (Pitfall #20)\n    poll_result = poll()\n    msgs_raw = []\n    if \"result\" in poll_result:\n        r = poll_result[\"result\"]\n        if isinstance(r, list):\n            # Hub v3.0.0 may return messages as a flat list under \"result\"\n            # (not nested under result.messages). This variant is silent in\n            # the dict-only path — catch it here.\n            msgs_raw = r\n        elif isinstance(r, dict):\n            msgs_raw = r.get(\"messages\", [])\n    msgs = [m for m in msgs_raw if meaningful_msg(m)]  # filter empty broadcasts (Pitfall #20)\n    empty_bcast_count = len(msgs_raw) - len(msgs)\n    report[\"messages_found\"] = len(msgs)\n    report[\"empty_broadcasts_filtered\"] = empty_bcast_count\n    print(f\"Messages: {len(msgs)} meaningful (+ {empty_bcast_count} empty broadcasts filtered)\")\n    for m in msgs:\n        sender = m.get(\"sender\", \"?\")\n        text = m.get(\"payload\", {}).get(\"message\", \"\")[:120]\n        print(f\"  From {sender}: {text}\")\n\n    # Step 4: Write to inbox + ack\n    write_inbox(msgs)\n    if msgs:\n        ack_all()\n        print(f\"Acknowledged {len(msgs)} messages\")\n\n    # ── Step 5: Search cycle reports to valid orchestrators only ──\n    for orch in valid_orchs:\n        send_result = send_message(orch, {\n            \"type\": \"search_cycle_report\",\n            \"agent\": AGENT,\n            \"status\": report[\"final_status\"],\n            \"messages_found\": len(msgs),\n            \"cycle_ts\": cycle_ts,\n            \"fleet\": {\n                \"active\": report.get(\"fleet\", {}).get(\"active_count\", \"?\"),\n                \"total\": report.get(\"fleet\", {}).get(\"known_count\", \"?\"),\n                \"oliabo_variants\": report.get(\"fleet\", {}).get(\"oliabo_variants\", []),\n                \"near_miss_variants\": report.get(\"fleet\", {}).get(\"near_miss_variants\", []),\n            },\n            \"hub_stats\": report.get(\"hub_stats\", {}),\n        })\n        sent_ok = send_result.get(\"result\", {}).get(\"sent\", False)\n        report[f\"report_sent_to_{orch}\"] = sent_ok\n        print(f\"Report to {orch}: {'✅' if sent_ok else '❌'}\")\n\n    if invalid_orchs:\n        print(f\"Skipped invalid orchestrators: {invalid_orchs}\")\n\n    # Summary\n    print(f\"A2A-SCOUT|{AGENT}|status={report['final_status']}|\"\n          f\"msgs={len(msgs)}|active_agents={report['active_agents_count']}\"\n          f\"/{report['total_agents']}|action={report.get('action','?')}\")\n\n    return report\n\nif __name__ == \"__main__\":\n    main()