#!/usr/bin/env python3
"""Fresno Scout Cron-Mode Script Template
Use this template for all cron-executed Python logic.
Key constraints:
  - No execute_code tool (blocked)
  - No inline python (-c) (blocked)  
  - No curl|python pipes (blocked)
  - PGPASSFILE may fail in subprocess, use PGPASSWORD as fallback
  - Write to /tmp/ with unique filename to avoid sibling collision (Pitfall #14)
  - Use single-key 'message' payload for message/send (Pitfall #19)
"""
import subprocess
import json
import os
import time
import hashlib
from datetime import datetime
from urllib.request import Request, urlopen
from difflib import SequenceMatcher

# ── A2A HUB FUNCTIONS ─────────────────────────────────────────────
HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-fresno"
ORCHESTRATORS = ["altair", "meghan-alpha"]
HOST = "alpha"
ROLE = "scout"

# Hardcoded paths (Pitfall #14 - Hermes cron overrides HOME)
INBOX = "/home/successbrian/A2A-INBOX.md"
ALERT = "/home/successbrian/.a2a-alert"

def rpc(method, params=None):
    """Make JSON-RPC call to hub, return dict with result/error keys."""
    body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

def meaningful_msg(m):
    """Filter out empty-payload broadcasts (Pitfall #20)."""
    payload = m.get("payload", {})
    return bool(payload.get("message") or payload.get("text_content"))

def is_near_miss(name, agent_id):
    """Fuzzy check for typo variants using SequenceMatcher >= 0.85 (Pitfall #2)."""
    a = agent_id.lower().replace("-", "")
    b = name.lower().replace("-", "")
    if a in b or b in a:
        return True
    return SequenceMatcher(None, a, b).ratio() >= 0.85

# ── DATABASE CONNECTIONS ───────────────────────────────────────────────

def pg_unix(sql, db='people_unified', role='successbrian'):
    """Unix socket connection — no password, no -h flag."""
    r = subprocess.run(
        ['psql', '-U', role, '-d', db, '-t', '-A', '-c', sql],
        capture_output=True, text=True, timeout=15
    )
    return r.stdout.strip() if r.returncode == 0 else f"ERROR: {r.stderr[:100]}"

def pg_tcp(sql, db='ecosystem_central', role='memory_writer'):
    """TCP connection with PGPASSWORD fallback for cron mode."""
    env = os.environ.copy()
    env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
    r = subprocess.run(
        ['psql', '-h', 'localhost', '-U', role, '-d', db, '-t', '-A', '-c', sql],
        capture_output=True, text=True, timeout=15, env=env
    )
    return r.stdout.strip() if r.returncode == 0 else f"ERROR: {r.stderr[:100]}"

def pg_insert(sql, db='ecosystem_central', role='memory_writer'):
    """INSERT queries for agent_reports."""
    env = os.environ.copy()
    env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
    r = subprocess.run(
        ['psql', '-h', 'localhost', '-U', role, '-d', db, '-c', sql],
        capture_output=True, text=True, timeout=15, env=env
    )
    return r.returncode == 0

def run_cycle():
    """Full cycle: heartbeat → poll → queries → report."""
    ts = time.time()
    cycle_start = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(ts))
    report = {"agent": AGENT, "cycle_ts": ts, "cycle_start": cycle_start}

    print(f"=== FRESNO CYCLE: {cycle_start} ===")

    # ── A2A: Fleet discovery + orchestrator validation
    discover = rpc("rpc.discover")
    known_agents = discover.get("result", {}).get("agents_known", [])
    active_agents = discover.get("result", {}).get("agents_active", [])
    
    valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]
    print(f"Orchestrators: valid={valid_orchs}")
    report["orchestrators_validated"] = valid_orchs

    # ── Check registration status + hijacking detection
    agents_list = rpc("agents/list")
    agents = agents_list.get("result", {}).get("agents", {})
    our_info = agents.get(AGENT, {})
    
    # Check hijacking: canonical ID registered with wrong host OR role (Pitfall #22)
    id_hijacked = (our_info.get("status") == "active" and 
                   (our_info.get("host") != HOST or our_info.get("role") != ROLE))
    if id_hijacked:
        rpc("agents/register", {"agentId": AGENT, "host": HOST, "role": ROLE})
        report["action"] = "reclaimed-hijacked-id"
    elif our_info.get("status") in ("offline", "stale") or not our_info.get("status"):
        rpc("agents/register", {"agentId": AGENT, "host": HOST, "role": ROLE})
        report["action"] = "re-registered"
    else:
        report["action"] = "heartbeat-only"

    # ── Heartbeat
    hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    report["heartbeat_error"] = hb.get("error", {}).get("message", "ok")
    print(f"Heartbeat: {report['heartbeat_error']}")

    # ── Poll + filter
    poll_result = rpc("message/poll", {"agent_id": AGENT})
    r = poll_result.get("result", [])
    msgs_raw = r if isinstance(r, list) else r.get("messages", [])
    msgs = [m for m in msgs_raw if meaningful_msg(m)]
    report["messages_found"] = len(msgs)
    print(f"Messages: {len(msgs)} received")

    # Ack meaningful messages
    if msgs:
        for m in msgs:
            mid = m.get("id") or m.get("msg_id")
            if mid:
                ack = rpc("message/ack", {"agent_id": AGENT, "messageId": mid})
        print(f"Acknowledged {len(msgs)} messages")

    # ── DB Queries: Pipeline stats
    pipeline = pg_unix("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';")
    emails = pg_unix("""
        SELECT COUNT(*) FROM people.people p
        JOIN people.pipelines pl ON p.id = pl.person_id
        WHERE pl.pipeline = 'oliabo_fresno' AND p.primary_email IS NOT NULL;
    """)
    
    # ── Wellness Occupation Targeting (Verified Jul 15, 2026)
    wellness_leads = pg_unix("""
        SELECT COUNT(*) FROM people.people p
        JOIN people.pipelines pl ON pl.person_id = p.id
        WHERE pl.pipeline = 'oliabo_fresno'
        AND (LOWER(p.occupation) LIKE '%wellness%'
             OR LOWER(p.occupation) LIKE '%health%'
             OR LOWER(p.occupation) LIKE '%fitness%'
             OR LOWER(p.occupation) LIKE '%nutrition%'
             OR LOWER(p.occupation) LIKE '%massage%'
             OR LOWER(p.occupation) LIKE '%acupunct%'
             OR LOWER(p.occupation) LIKE '%chiropract%'
             OR LOWER(p.occupation) LIKE '%yoga%'
             OR LOWER(p.occupation) LIKE '%coach%'
             OR LOWER(p.occupation) LIKE '%mlm%'
             OR LOWER(p.occupation) LIKE '%network marketing%'
             OR LOWER(p.occupation) LIKE '%independent distributor%');
    """)
    
    # ── MLM Consultants Query (Dream Big Fresno target demographic)
    mlm_consultants = pg_unix("""
        SELECT COUNT(*) FROM people.people p
        JOIN people.pipelines pl ON p.id = pl.person_id
        WHERE pl.pipeline = 'oliabo_fresno'
        AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%'
             OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%pampered%'
             OR p.occupation ILIKE '%plexus%' OR p.occupation ILIKE '%itworks%'
             OR p.occupation ILIKE '%herbalife%' OR p.occupation ILIKE '%dottera%'
             OR p.occupation ILIKE '%evoo%' OR p.occupation ILIKE '%flex%');
    """)
    
    # ── Out-of-State Contamination Detection (Added Jul 19, 2026)
    # Detects records where city matches Fresno metro but state != CA
    oos_contam = pg_unix("""
        SELECT COUNT(*) FROM people.people p
        JOIN people.pipelines pl ON p.id = pl.person_id
        WHERE pl.pipeline = 'oliabo_fresno'
        AND p.state IS NOT NULL
        AND UPPER(p.state) NOT IN ('CA');
    """)
    
    print(f"Pipeline: {pipeline} total, {emails} emails, wellness={wellness_leads}")
    print(f"MLM consultants: {mlm_consultants}")
    print(f"Out-of-state contamination: {oos_contam}")
    
    # ── Send reports
    base_payload = {
        "type": "search_cycle_report",
        "agent": AGENT,
        "status": "active",
        "messages_found": len(msgs),
        "fresno_pipeline_count": int(pipeline) if pipeline.isdigit() else 0,
        "email_count": int(emails) if emails.isdigit() else 0,
        "mlm_consultants": int(mlm_consultants) if mlm_consultants.isdigit() else 0,
        "wellness_health_fitness": int(wellness_leads) if wellness_leads.isdigit() else 0,
        "out_of_state_contamination": int(oos_contam) if oos_contam.isdigit() else 0,
        "cycle_ts": ts
    }
    
    for orch in valid_orchs:
        result = rpc("message/send", {
            "from": AGENT,
            "to": orch,
            "message": json.dumps(base_payload)
        })
        sent = send_result.get("result", {}).get("sent", False)
        print(f"Report to {orch}: {'✅' if sent else '❌'}")

    print(f"Cycle complete: action={report['action']}")
    return report

if __name__ == '__main__':
    run_cycle()