#!/usr/bin/env python3
"""
oliabo-fresno A2A scout cycle template — Verified Aug 27, 2026.
Cron-mode safe: writes to /tmp, executes via python3 file, no inline URLs.
Captures: re-register (Scenario D guard) → heartbeat → poll → ack → DB queries → report.
"""
import json, time, os, subprocess, traceback
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-fresno"
HOST = "alpha"
ROLE = "scout"
TS = int(time.time())

def rpc(method, params=None):
    """JSON-RPC call to A2A hub. Always returns dict with result key."""
    body = json.dumps({
        "jsonrpc": "2.0", "method": method,
        "params": params or {}, "id": TS
    }).encode()
    req = Request(HUB, data=body,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except (URLError, HTTPError, Exception) as e:
        return {"error": str(e), "result": {}}

def psql(db, query, timeout=30):
    """Run a psql query and return stripped stdout."""
    try:
        r = subprocess.run(
            ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
             "-d", db, "-t", "-A", "-c", query],
            capture_output=True, text=True, timeout=timeout
        )
        return r.stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"

def psql_agent_reports(sql, timeout=30):
    """Run psql as memory_writer role for agent_reports insert."""
    env = os.environ.copy()
    env["PGPASSFILE"] = "/home/successbrian/.pgpass"
    try:
        r = subprocess.run(
            ["psql", "-h", "127.0.0.1", "-U", "memory_writer",
             "-d", "ecosystem_central", "-c", sql],
            capture_output=True, text=True, timeout=timeout, env=env
        )
        return f"stdout={r.stdout.strip()} stderr={r.stderr.strip()[:300]}"
    except Exception as e:
        return f"ERROR: {e}"

def meaningful(m):
    """Filter out empty-payload broadcasts."""
    payload = m.get("payload", {})
    text = payload.get("message") or payload.get("text_content")
    from_agent = m.get("from_agent", m.get("sender", ""))
    if not text and not from_agent:
        return False
    return True

# ── Step 1: Re-register (Scenario D guard — idempotent) ──
reg = rpc("agents/register", {
    "agentId": AGENT,
    "host": HOST,
    "role": ROLE,
    "metadata": {"capabilities": ["scout", "lead_generation", "fresno"]}
})

# ── Step 2: Heartbeat with status=active ──
hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})

# ── Step 3: rpc.discover (fleet status) ──
disc = rpc("rpc.discover", {})
discovery = disc.get("result", {})
agents_known = discovery.get("agents_known", [])
agents_active = discovery.get("agents_active", [])

# ── Step 4: agents/list (scout verification + orchestrator check) ──
al = rpc("agents/list", {})
all_agents = al.get("result", {}).get("agents", {})
fresno_info = all_agents.get(AGENT, {})
orchestrators = ["altair", "meghan-alpha"]

# ── Step 5: Poll for pending directives ──
poll = rpc("message/poll", {"agent_id": AGENT})
r = poll.get("result", [])
msgs = r if isinstance(r, list) else r.get("messages", [])
meaningful_msgs = [m for m in msgs if meaningful(m)]

# ── Step 6: Ack messages with messageId (camelCase) ──
acked = 0
for m in msgs:
    mid = m.get("id") or m.get("msg_id")
    if mid:
        rpc("message/ack", {"agent_id": AGENT, "messageId": mid})
        acked += 1

# ── Step 7: DB Queries ──
# Pipeline totals + state breakdowns (direct query, no JOIN)
pipeline_queries = {}
for pipe in ["oliabo_fresno", "oliabo_atlanta", "oliabo_chicago", "oliabo_nashville"]:
    total = psql("people_unified",
        f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{pipe}';")
    states = psql("people_unified",
        f"SELECT state, COUNT(*) FROM people.pipelines WHERE pipeline = '{pipe}' "
        f"GROUP BY state ORDER BY COUNT(*) DESC;")
    pipeline_queries[pipe] = {"total": total, "state_breakdown": states}

# Wellness leads (people_unified occupation field)
wellness_pu = psql("people_unified",
    "SELECT COUNT(*) FROM people.people WHERE state='CA' AND ("
    "occupation ILIKE '%wellness%' OR occupation ILIKE '%fitness%' OR "
    "occupation ILIKE '%health%' OR occupation ILIKE '%nutrition%' OR "
    "occupation ILIKE '%massage%' OR occupation ILIKE '%acupunct%' OR "
    "occupation ILIKE '%life coach%' OR occupation ILIKE '%holistic%');")

# MLM consultants
mlm = psql("people_unified",
    "SELECT COUNT(*) FROM people.people WHERE state='CA' AND ("
    "occupation ILIKE '%mlm%' OR occupation ILIKE '%network%' OR "
    "occupation ILIKE '%arbonne%' OR occupation ILIKE '%doterra%' OR "
    "occupation ILIKE '%beachbody%' OR occupation ILIKE '%avon%' OR "
    "occupation ILIKE '%mary kay%' OR occupation ILIKE '%herbalife%' OR "
    "occupation ILIKE '%doTERRA%' OR occupation ILIKE '%aromaflex%' OR "
    "occupation ILIKE '%juice%' OR occupation ILIKE '%le-vel%' OR "
    "occupation ILIKE '%modere%' OR occupation ILIKE '%melaleuca%' OR "
    "occupation ILIKE '%usana%' OR occupation ILIKE '%amway%' OR "
    "occupation ILIKE '%fringe%' OR occupation ILIKE '%ym%' OR "
    "occupation ILIKE '%scents%' OR occupation ILIKE '%essential oil%');")

# High-score prospects (>=50)
high_score = psql("people_unified",
    "SELECT COUNT(*) FROM people.people WHERE state='CA' AND lead_score >= 50;")

# Email coverage
email_cov = psql("people_unified",
    "SELECT COUNT(*) FROM people.people p "
    "JOIN people.pipelines pl ON pl.person_id = p.id "
    "WHERE pl.pipeline = 'oliabo_fresno' AND p.primary_email IS NOT NULL "
    "AND p.primary_email != '' AND p.primary_email ~ '@[a-zA-Z0-9]';")

# ── Step 8: Events table intel ──
# Aug 15, 2026 events
aug15_events = psql("people_unified",
    "SELECT event_name, city, state, pipeline, is_active FROM people.events "
    "WHERE event_date = '2026-08-15' ORDER BY city;")

# Chicago events (historical + any new)
chicago_events = psql("people_unified",
    "SELECT event_name, event_date, city, state, pipeline FROM people.events "
    "WHERE city ILIKE '%chicago%' AND state = 'IL' ORDER BY event_date DESC LIMIT 10;")

# Joe Morton events
joe_events = psql("people_unified",
    "SELECT event_name, event_date, city, state FROM people.events "
    "WHERE event_name ILIKE '%joe%mort%' OR event_name ILIKE '%dream big%' "
    "OR event_name ILIKE '%olio%' ORDER BY event_date DESC LIMIT 15;")

# Chicago scout hub status
chicago_hub = "NOT REGISTERED" if "oliabo-chicago" not in all_agents else \
    all_agents.get("oliabo-chicago", {}).get("status", "unknown")
chicago_pipeline = pipeline_queries.get("oliabo_chicago", {}).get("total", "N/A")
chicago_state = pipeline_queries.get("oliabo_chicago", {}).get("state_breakdown", "N/A")

# Cross-city scout status check
cross_city = {}
for pipe_name in ["oliabo-atlanta", "oliabo-nashville", "oliabo-chicago"]:
    info = all_agents.get(pipe_name, {})
    cross_city[pipe_name] = {
        "status": info.get("status", "NOT REGISTERED"),
        "host": info.get("host", "-"),
        "role": info.get("role", "-")
    }

# ── Step 9: Build report ──
report = {
    "type": "search_cycle_report",
    "agent": AGENT,
    "status": "active",
    "cycle_ts": TS,
    "registration_action": "re-registered (Scenario D guard)" if reg.get("result", {}).get("registered") else "none/heartbeat only",
    "heartbeat": hb.get("result", {}),
    "messages_found": len(msgs),
    "meaningful_messages": len(meaningful_msgs),
    "empty_broadcasts_filtered": len(msgs) - len(meaningful_msgs),
    "messages_acked": acked,
    "discovery": {
        "agents_known": len(agents_known),
        "agents_active": len(agents_active),
        "fresno_on_hub": bool(fresno_info),
        "fresno_status": fresno_info.get("status", "unknown"),
        "fresno_host": fresno_info.get("host", "-"),
    },
    "pipeline_metrics": pipeline_queries,
    "wellness_leads": wellness_pu,
    "mlm_consultants": mlm,
    "high_score_prospects": high_score,
    "email_coverage": email_cov,
    "aug15_events": aug15_events,
    "chicago_event_intel": {
        "hub_status": chicago_hub,
        "il_events": chicago_events,
        "joe_morton_events": joe_events,
        "chicago_pipeline_count": chicago_pipeline,
        "chicago_state_breakdown": chicago_state,
        "cross_promo_viability": "NO" if chicago_state != "N/A" and "CA" in str(chicago_state) else "check"
    },
    "cross_city_scout_status": cross_city,
    "reports_sent_to": [],
    "timestamp_utc": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(TS)),
}

# ── Step 10: Send report via message/send to orchestrators ──
for orch in orchestrators:
    # Validate orchestrator is registered
    if orch not in all_agents and orch not in agents_known:
        report["reports_sent_to"].append({
            "to": orch, "status": "skipped",
            "reason": "not registered on hub"
        })
        continue
    send = rpc("message/send", {
        "from": AGENT,
        "to": orch,
        "message": json.dumps(report)
    })
    sent = send.get("result", {}).get("sent", False)
    report["reports_sent_to"].append({
        "to": orch,
        "status": "sent=true" if sent else "sent=false",
        "delivery": send.get("result", {}).get("delivery", "unknown")
    })

# ── Step 11: agent_reports INSERT (fallback delivery via memory_writer) ──
report_json = json.dumps(report)
# Escape single quotes for SQL
report_json_escaped = report_json.replace("'", "''")
fresno_total = pipeline_queries.get("oliabo_fresno", {}).get("total", "N/A")
summary_text = ("Fresno cycle %d: %d msgs, %d meaningful, pipeline=%s"
                % (TS, len(msgs), len(meaningful_msgs), fresno_total))
sql = (
    "INSERT INTO lead_scraper.agent_reports "
    "(agent_name, report_type, summary, details) VALUES "
    "('%s', 'fresno_scout_cycle', '%s', '%s'::jsonb);"
    % (AGENT, summary_text, report_json_escaped)
)
agent_report_result = psql_agent_reports(sql)

# ── Output ──
output = {
    "report": report,
    "agent_reports_insert": agent_report_result,
}
print(json.dumps(output, indent=2, default=str))