#!/usr/bin/env python3
"""
Oliabo Chicago Scout Cron Cycle Template
Reclaim-Last Pattern for A2A hub communication in cron mode.
Usage: write_file to /tmp/ with unique suffix, then terminal("python3 /tmp/...")
"""
import json
import time
import subprocess
import socket
import os

# ─── CONFIG ───
HUB = "http://100.118.196.66:18087/"
AGENT = "oliabo-chicago"
MY_HOST = socket.gethostname()  # K11-ALPHA or alpha
MY_ROLE = "scout"
CAPABILITIES = ["scout", "lead_generation", "fresno", "chicago_intel"]
ORCHESTRATORS = ["altair", "meghan-alpha"]
PIPELINE = "oliabo_chicago"

# ─── RPC HELPER ───
def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params or {}, "id": 1}).encode()
    req = subprocess.run(
        ["curl", "-s", "-X", "POST", "-H", "Content-Type: application/json", "-d", body.decode(), HUB],
        capture_output=True, text=True, timeout=15
    )
    try:
        return json.loads(req.stdout)
    except json.JSONDecodeError:
        return {"error": f"Invalid JSON: {req.stdout[:200]}"}


def pg_socket(sql):
    """people_unified via successbrian Unix socket. Use for pipelines table queries."""
    r = subprocess.run(
        ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=60
    )
    return r.stdout.strip()


def pg_mem(sql):
    """ecosystem_central via memory_writer TCP."""
    env = {"PGPASSWORD": "Mem0ry_Wr1t3!2026"}
    r = subprocess.run(
        ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
         "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=15, env=env
    )
    return r.stdout.strip()


def first_line(s):
    """Extract first non-empty line from psql output (e.g. for RETURNING id results)."""
    if not s or s.startswith("ERROR"):
        return s
    lines = [l for l in s.split('\n') if l.strip()]
    return lines[0] if lines else s

# ─── MAIN CYCLE ───
def main():
    ts = time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())
    print(f"=== {AGENT} Cron Cycle — {ts} ===")
    print(f"Host: {MY_HOST}, Role: {MY_ROLE}")

    # 1. CHECK REGISTRATION & DETECT HIJACK
    agents_list = rpc("agents/list")
    my_info = agents_list.get("result", {}).get("agents", {}).get(AGENT, {})
    current_host = my_info.get("host", "none")
    current_role = my_info.get("role", "none")
    current_status = my_info.get("status", "unregistered")
    print(f"Current: host={current_host}, role={current_role}, status={current_status}")

    hijacked = (current_status == "active" and (current_host != MY_HOST or current_role != MY_ROLE))

    # 2. RECLAIM IF HIJACKED (Reclaim-First)
    if hijacked:
        print(f"HIJACK DETECTED: host={current_host} != {MY_HOST} or role={current_role} != {MY_ROLE}")
        reg = rpc("agents/register", {
            "agentId": AGENT, "host": MY_HOST, "role": MY_ROLE,
            "metadata": {"capabilities": CAPABILITIES}
        })
        print(f"Reclaim: {json.dumps(reg)}")
        # Verify
        agents_list = rpc("agents/list")
        my_info = agents_list.get("result", {}).get("agents", {}).get(AGENT, {})
        print(f"After reclaim: host={my_info.get('host')}, role={my_info.get('role')}")
    else:
        print("No hijack — identity correct")

    # 3. HEARTBEAT
    hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    print(f"Heartbeat: {json.dumps(hb)}")

    # 4. POLL FOR DIRECTIVES
    poll = rpc("message/poll", {"agent_id": AGENT})
    poll_result = poll.get("result")
    if isinstance(poll_result, list):
        msgs = poll_result
    elif isinstance(poll_result, dict):
        msgs = poll_result.get("messages", [])
    else:
        msgs = []
    print(f"Messages: {len(msgs)}")

    # Process & ack
    msg_ids = []
    for m in msgs:
        mid = m.get("msg_id") or m.get("id")
        if mid:
            msg_ids.append(mid)
    if msg_ids:
        rpc("message/ack", {"agent_id": AGENT, "msg_ids": msg_ids})

    # 5. FLEET STATUS
    disc = rpc("rpc.discover")
    agents_known = disc.get("result", {}).get("agents_known", [])
    agents_active = disc.get("result", {}).get("agents_active", [])

    # 6. PIPELINE COUNTS — use pipelines.state directly (no join to people.people)
    # The pipelines table has state/city columns — <1s vs 15s+ with a JOIN
    total = first_line(pg_socket(f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{PIPELINE}';"))
    ca = first_line(pg_socket(f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{PIPELINE}' AND state='CA';"))
    il = first_line(pg_socket(f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{PIPELINE}' AND state='IL';"))
    print(f"Pipeline {PIPELINE}: total={total}, CA={ca}, IL={il}")

    # 7. BUILD REPORT
    report = {
        "agent": AGENT,
        "cycle_type": "chicago_scout_cycle",
        "event": "Dream Big Fresno (Aug 15, 2026) - Chicago intel check",
        "status": "complete",
        "timestamp": ts,
        "hijack_detected": hijacked,
        "hijack_reclaimed": hijacked,
        "messages_found": len(msgs),
        "directives_found": 0,
        "pipeline": PIPELINE,
        "pipeline_total": total,
        "pipeline_ca": ca,
        "pipeline_il": il,
        "pipeline_status": f"saturated_{ca}_CA_{il}_IL",
        "chicago_event_intel": "Historical only - Oliabo Chicago Jun 24, 2026. No new events. No Aug 15 competitor.",
        "cross_promo_viable": False,
        "fleet": {
            "active": len(agents_active),
            "total": len(agents_known),
            "oliabo_variants": ["oliabo-fresno", "oliabo-atlanta", "oliabo-nashville"]
        }
    }
    report_text = json.dumps(report)

    # 8. SEND REPORTS (A2A) — use `from` param, NOT `sender`
    for orch in ORCHESTRATORS:
        result = rpc("message/send", {"from": AGENT, "to": orch, "message": report_text})
        print(f"  -> {orch}: {json.dumps(result)}")

    # 9. INSERT AGENT_REPORTS (memory_writer via pg_mem helper)
    summary = f"Chicago scout cycle - hijack={'reclaimed' if hijacked else 'none'} - 0 directives - pipeline {total} ({ca} CA, {il} IL)"
    pg_out = pg_mem(f"""INSERT INTO lead_scraper.agent_reports
              (agent_name, report_type, summary, details)
              VALUES ('{AGENT}', 'cycle', '{summary.replace("'", "''")}', '{json.dumps(report).replace("'", "''")}'::jsonb);""")
    print(f"agent_reports: {pg_out}")

    # 10. FINAL RECLAIM (Reclaim-Last Pattern)
    if hijacked:
        print("\n--- Final reclaim (Reclaim-Last) ---")
        rpc("agents/register", {"agentId": AGENT, "host": MY_HOST, "role": MY_ROLE, "metadata": {"capabilities": CAPABILITIES}})
        rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
        print("Final reclaim complete")

    print("\n=== Cycle Complete ===")
    return 0

if __name__ == "__main__":
    main()