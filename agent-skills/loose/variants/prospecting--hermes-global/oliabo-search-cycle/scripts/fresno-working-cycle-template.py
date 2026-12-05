#!/usr/bin/env python3
"""Fresno Scout Cycle - Working Template for Cron Execution
Verified July 20, 2026 - Working pattern for A2A hub + PostgreSQL access
"""
import json
import subprocess
from urllib.request import Request, urlopen
from datetime import datetime

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-fresno"

def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

def query_db(sql):
    cmd = ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-c", sql]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return result.stdout.strip() if result.returncode == 0 else None
    except Exception as e:
        return None

def main():
    report = {
        "cycle_ts": int(datetime.utcnow().timestamp()),
        "agent": AGENT,
        "pipeline_total": int(query_db("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';") or 0),
        "email_verified_ca": int(query_db("SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.primary_email IS NOT NULL AND p.primary_email != '' AND UPPER(p.state) = 'CA';") or 0),
        "wellness_leads_ca": int(query_db("SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA' AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%' OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%');") or 0),
        "mlm_consultants_ca": int(query_db("SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA' AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%' OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%pampered%' OR p.occupation ILIKE '%plexus%' OR p.occupation ILIKE '%itworks%' OR p.occupation ILIKE '%herbalife%' OR p.occupation ILIKE '%dottera%' OR p.occupation ILIKE '%evoo%' OR p.occupation ILIKE '%flex%' OR p.occupation ILIKE '%mlm%');") or 0),
        "out_of_state_contamination": int(query_db("SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.state IS NOT NULL AND UPPER(p.state) NOT IN ('CA');") or 0),
        "aug_15_events": query_db("SELECT event_name, city, state, venue FROM people.events WHERE event_date = '2026-08-15';"),
    }
    
    # Heartbeat
    rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    
    # Poll for directives
    poll = rpc("message/poll", {"agent_id": AGENT})
    msgs = poll.get("result", []) if isinstance(poll.get("result", []), list) else poll.get("result", {}).get("messages", [])
    report["messages_found"] = len(msgs)
    
    # Send report
    rpc("message/send", {"to": "altair", "content": json.dumps(report)})
    
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()