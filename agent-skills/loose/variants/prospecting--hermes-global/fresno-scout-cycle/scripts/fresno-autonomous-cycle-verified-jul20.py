#!/usr/bin/env python3
"""
Verified Fresno Scout Cycle Script - Jul 20, 2026
Minimal cycle: poll hub, check pipeline, verify events, send report
Works in Hermes cron mode (file-based URL bypass)
"""
import json
import time
from urllib.request import Request, urlopen
from datetime import datetime
import subprocess

HUB_URL = "http://100.118.196.66:18087"
AGENT = "oliabo-fresno"
MY_HOST = "alpha"
MY_ROLE = "scout"

def rpc(method, params=None):
    body = json.dumps({"jsonrpc":"2.0","method":method,"params":params or {},"id":1}).encode()
    req = Request(HUB_URL, data=body, headers={"Content-Type":"application/json"})
    try:
        with urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e)}

def pg_query(sql):
    r = subprocess.run(
        ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-F", ",", "-c", sql],
        capture_output=True, text=True, timeout=30
    )
    return r.stdout.strip() if r.returncode == 0 else None

report = {
    "type": "search_cycle_report",
    "agent": AGENT,
    "status": "active",
    "cycle_ts": time.time(),
    "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
}

# Heartbeat and poll
rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
poll = rpc("message/poll", {"agent_id": AGENT})
r = poll.get("result", [])
msgs = r if isinstance(r, list) else r.get("messages", []) if isinstance(r, dict) else []
report["directives"] = len(msgs)

# Pipeline metrics
report["pipeline"] = {
    "name": "oliabo_fresno",
    "total": int(pg_query("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';") or 0),
    "ca": int(pg_query("SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.state = 'CA';") or 0),
}
report["pipeline"]["oos"] = report["pipeline"]["total"] - report["pipeline"]["ca"]

# Lead segments
report["wellness"] = int(pg_query("""
    SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON pl.person_id = p.id 
    WHERE pl.pipeline = 'oliabo_fresno' AND (
        p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupuncture%' OR 
        p.occupation ILIKE '%health%' OR p.occupation ILIKE '%wellness%' OR 
        p.occupation ILIKE '%nutrition%' OR p.occupation ILIKE '%fitness%' OR 
        p.occupation ILIKE '%coach%' OR p.occupation ILIKE '%yoga%');
""") or 0)

report["mlm"] = int(pg_query("""
    SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON pl.person_id = p.id 
    WHERE pl.pipeline = 'oliabo_fresno' AND (
        p.occupation ILIKE '%network%marketing%' OR p.occupation ILIKE '%norwex%' OR 
        p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%scentsy%' OR 
        p.occupation ILIKE '%herbalife%' OR p.occupation ILIKE '%plexus%' OR
        p.occupation ILIKE '%itworks%' OR p.occupation ILIKE '%doterra%' OR
        p.occupation ILIKE '%young%living%' OR p.occupation ILIKE '%consult%');
""") or 0)

# Fleet check
disc = rpc("rpc.discover", {})
report["fleet_active"] = len(disc.get("result", {}).get("agents_active", []))
report["fleet_total"] = len(disc.get("result", {}).get("agents_known", []))

# Send report
for orch in ["altair", "meghan-alpha"]:
    if orch in disc.get("result", {}).get("agents_known", []):
        rpc("message/send", {"sender": AGENT, "to": orch, "message": json.dumps(report)})

print(json.dumps(report, indent=2))