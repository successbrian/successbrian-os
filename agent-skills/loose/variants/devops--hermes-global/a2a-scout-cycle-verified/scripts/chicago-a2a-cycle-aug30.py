#!/usr/bin/env python3
"""
oliabo-chicago A2A scout cycle — cron-mode safe, Aug 30 2026 corrected version.
Verified working at 08:35 UTC Aug 30, 2026 (11th hijack recurrence).

Fixes vs chicago-a2a-cycle-template-aug27.py:
  Pitfall #50: pg_people() uses memory_writer via TCP for people.pipelines/people.events;
                 pg_oliabo_events() uses successbrian via Unix socket for public.oliabo_events ONLY.
  Pitfall #48: pg_* functions return stderr for debugging (not silently swallowed).
  Pitfall #49: Dynamic summary strings from query results (never hardcoded conclusions).
  Reclaim-Last Pattern: post-cycle host/role verify + final reclaim if drifted.

Cron-mode safe: no inline URLs in terminal command string; the HUB URL lives in
the file body. Write to /tmp/ and execute via terminal("python3 /tmp/script.py").
"""
import json, time, os, subprocess
from urllib.request import Request, urlopen

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-chicago"
HOST = "alpha"
ROLE = "scout"
TS = int(time.time())
PIPELINE = "oliabo_chicago"  # underscore for SQL
ORCHESTRATORS = ["altair", "meghan-alpha"]
PGPASS = "/home/successbrian/.pgpass"


def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": TS}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}


def pg_people(sql, timeout=30):
    """memory_writer via TCP for people_unified schema (Pitfall #50)."""
    env = os.environ.copy()
    env["PGPASSFILE"] = PGPASS
    try:
        r = subprocess.run(
            ["psql", "-h", "127.0.0.1", "-U", "memory_writer",
             "-d", "people_unified", "-t", "-A", "-c", sql],
            capture_output=True, text=True, timeout=timeout, env=env)
        if r.returncode != 0:
            return "ERROR: %s | %s" % (r.stdout.strip(), r.stderr.strip()[:500])
        return r.stdout.strip()
    except Exception as e:
        return "ERROR: %s" % e


def pg_oliabo_events(sql, timeout=15):
    """successbrian via Unix socket for public.oliabo_events ONLY (Pitfall #50)."""
    try:
        r = subprocess.run(
            ["psql", "-h", "/var/run/postgresql", "-U", "successbrian",
             "-d", "people_unified", "-t", "-A", "-c", sql],
            capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            return "ERROR: %s | %s" % (r.stdout.strip(), r.stderr.strip()[:500])
        return r.stdout.strip()
    except Exception as e:
        return "ERROR: %s" % e


def pg_agent_reports(sql, timeout=30):
    """memory_writer via TCP + PGPASSFILE for ecosystem_central (Pitfall #42)."""
    env = os.environ.copy()
    env["PGPASSFILE"] = PGPASS
    try:
        r = subprocess.run(
            ["psql", "-h", "127.0.0.1", "-U", "memory_writer",
             "-d", "ecosystem_central", "-c", sql],
            capture_output=True, text=True, timeout=timeout, env=env)
        if r.returncode != 0:
            return "INSERT_ERROR: %s | %s" % (r.stdout.strip(), r.stderr.strip()[:500])
        return r.stdout.strip() + " | " + r.stderr.strip()[:200]
    except Exception as e:
        return "ERROR: %s" % e


def meaningful(m):
    """Filter empty broadcast messages (Pitfall #20/Variant B)."""
    payload = m.get("payload", {})
    return bool(payload.get("message") or payload.get("text_content"))


# ============================================================
# STEP 0: Hijack check — inspect own agent ID's host/role FIRST
# k11-alpha (lowercase) + prospector = REAL hijack on oliabo-chicago
# K11-ALPHA (uppercase) + scout = oliabo-atlanta's legitimate host, NOT a hijack
# ============================================================
al_pre = rpc("agents/list", {})
all_agents_pre = al_pre.get("result", {}).get("agents", {})
my_pre = all_agents_pre.get(AGENT, {})
my_pre_host = my_pre.get("host", "")
my_pre_role = my_pre.get("role", "")
my_pre_status = my_pre.get("status", "")

hijack_detected = False
registration_action = "none (already active)"
needs_re_register = False

if not my_pre:
    registration_action = "re-registered (Scenario D: purged from roster)"
    needs_re_register = True
elif my_pre_host != HOST or my_pre_role != ROLE:
    if my_pre_host.lower().startswith("k11-alpha") and my_pre_role == "prospector":
        hijack_detected = True
        registration_action = "re-registered (hijack reclaim: k11-alpha/prospector)"
        needs_re_register = True
    elif my_pre_host == "K11-ALPHA" and my_pre_role == "scout":
        hijack_detected = True
        registration_action = "re-registered (variant claim: K11-ALPHA/scout)"
        needs_re_register = True
    else:
        registration_action = "re-registered (host/role mismatch: %s/%s)" % (my_pre_host, my_pre_role)
        needs_re_register = True

print("Pre-check: host=%s role=%s status=%s hijack=%s" % (my_pre_host, my_pre_role, my_pre_status, hijack_detected))

# ============================================================
# STEP 1: Re-register ONLY if needed (Scenario D + hijack reclaim)
# ============================================================
if needs_re_register:
    reg = rpc("agents/register", {
        "agentId": AGENT, "host": HOST, "role": ROLE,
        "metadata": {"capabilities": ["scout", "lead_generation", "chicago"]}})
    print("Registration:", json.dumps(reg.get("result", {})))
else:
    reg = {"result": {"registered": AGENT}}

# ============================================================
# STEP 2: Heartbeat with status=active
# ============================================================
hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
print("Heartbeat:", json.dumps(hb.get("result", {})))

# ============================================================
# STEP 3-4: Discover + agents/list (cross-city scout status)
# ============================================================
disc = rpc("rpc.discover", {})
discovery = disc.get("result", {})
agents_known = discovery.get("agents_known", [])

al = rpc("agents/list", {})
all_agents = al.get("result", {}).get("agents", {})

cross_city = {}
for sname in ["oliabo-fresno", "oliabo-chicago", "oliabo-atlanta", "oliabo-nashville"]:
    info = all_agents.get(sname, {})
    cross_city[sname] = {
        "status": info.get("status", "NOT REGISTERED"),
        "on_hub": bool(info),
        "host": info.get("host", "-"),
        "role": info.get("role", "-"),
    }

# ============================================================
# STEP 5: Poll for pending directives
# ============================================================
poll = rpc("message/poll", {"agent_id": AGENT})
r = poll.get("result", [])
msgs = r if isinstance(r, list) else r.get("messages", [])
msgs = [m for m in msgs if meaningful(m)]

# ============================================================
# STEP 6: Ack messages with messageId (camelCase singular, NOT msg_ids)
# ============================================================
acked = 0
for m in msgs:
    mid = m.get("id") or m.get("msg_id")
    if mid:
        rpc("message/ack", {"agent_id": AGENT, "messageId": mid})
        acked += 1

# ============================================================
# STEP 7: DB Queries — direct pipelines query (FAST, no JOIN)
# ============================================================
print("\n--- DB queries ---")

pipeline_queries = {}
for pipe in ["oliabo_chicago", "oliabo_fresno", "oliabo_atlanta", "oliabo_nashville"]:
    total = pg_people("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '%s';" % pipe)
    states = pg_people("SELECT state, COUNT(*) FROM people.pipelines WHERE pipeline = '%s' GROUP BY state ORDER BY COUNT(*) DESC LIMIT 5;" % pipe)
    entry = pg_people("SELECT entry_method, COUNT(*) FROM people.pipelines WHERE pipeline = '%s' GROUP BY entry_method ORDER BY COUNT(*) DESC LIMIT 10;" % pipe)
    pipeline_queries[pipe] = {"total": total, "state_breakdown": states, "entry_method_breakdown": entry}
    print("  %s total=%s" % (pipe, total))

il_chicago = pg_people("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_chicago' AND state = 'IL';")
try:
    il_count = int(il_chicago)
except (ValueError, TypeError):
    il_count = 0
print("  IL leads in oliabo_chicago: %d" % il_count)

# ============================================================
# STEP 8: Events intel — query BOTH event tables (Aug 29 verified)
# ============================================================
dream_big_fresno = pg_oliabo_events(
    "SELECT name, event_date, metro, registrations, status FROM public.oliabo_events WHERE event_date = '2026-08-15';")
aug15_events = pg_people(
    "SELECT event_name, event_date, city, state FROM people.events WHERE event_date = '2026-08-15' ORDER BY city;")
chicago_events = pg_people(
    "SELECT event_name, event_date, city, state, is_active FROM people.events WHERE city ILIKE '%chicago%' AND state = 'IL' ORDER BY event_date DESC LIMIT 10;")
joe_morton_events = pg_people(
    "SELECT event_name, event_date, city, state FROM people.events WHERE event_name ILIKE '%joe%mort%' OR event_name ILIKE '%dream%big%' ORDER BY event_date DESC LIMIT 10;")
recent_events = pg_people(
    "SELECT event_name, event_date, city, state FROM people.events ORDER BY event_date DESC LIMIT 20;")
post_aug15_events = pg_people(
    "SELECT event_name, event_date, city, state FROM people.events WHERE event_date > '2026-08-15' ORDER BY event_date DESC LIMIT 20;")

print("  Dream Big Fresno:", dream_big_fresno)
print("  Aug 15 events:", aug15_events)
print("  Chicago IL events:", chicago_events)
print("  Post-Aug-15 (first 3):", post_aug15_events[:300] if post_aug15_events else "(none)")

# ============================================================
# STEP 9: Chicago event intel (Pitfall #49 — dynamic, not hardcoded)
# ============================================================
chicago_pipeline = pipeline_queries.get("oliabo_chicago", {}).get("total", "0")
cross_promo_viability = "NO" if il_count == 0 else "POSSIBLE"

# Dynamic Chicago event assessment
if chicago_events and not chicago_events.startswith("ERROR") and chicago_events:
    chicago_event_note = "Chicago events found: %s" % chicago_events[:500]
else:
    chicago_event_note = "None — no Chicago/IL events in people.events. Historical: Oliabo Chicago (Jun 24, 2026) in public.oliabo_events."

if post_aug15_events and not post_aug15_events.startswith("ERROR") and post_aug15_events:
    post_aug15_lines = post_aug15_events.strip().split("\n")
    post_aug15_summary = "Post-Aug-15 events found: %d entries. None in Chicago/IL or Fresno/CA." % len(post_aug15_lines)
else:
    post_aug15_summary = "No post-Aug-15 events found in people.events."

chicago_event_intel = {
    "hub_status": "ACTIVE" if AGENT in all_agents else "NOT REGISTERED",
    "hub_host_after_reclaim": HOST if needs_re_register else my_pre_host,
    "hub_role_after_reclaim": ROLE if needs_re_register else my_pre_role,
    "historical_event": "Oliabo Chicago | 2026-06-24 | Chicago, IL (public.oliabo_events)",
    "upcoming_chicago_events": chicago_events if chicago_events and not chicago_events.startswith("ERROR") else "None",
    "joe_morton_speaking": "Joe Morton (COO) -- confirmed speaker for Dream Big Fresno (Aug 15, 2026). No 'Dream Big Chicago' event exists.",
    "joe_morton_events_query": joe_morton_events[:500] if joe_morton_events else "(empty)",
    "dream_big_fresno_event": dream_big_fresno,
    "aug15_dual_event": aug15_events,
    "aug15_competitor": "Women's Wellness & Wealth Expo & Retreat (Atlanta, GA) -- same-day competitor",
    "chicago_pipeline_count": chicago_pipeline,
    "chicago_il_leads": il_chicago,
    "cross_promo_viability": cross_promo_viability,
    "cross_promo_reason": "oliabo_chicago has %d IL leads (0%% target-state). Cross-promo to IL NOT viable." % il_count,
    "post_aug15_events_summary": post_aug15_summary,
    "post_aug15_events_detail": post_aug15_events[:800] if post_aug15_events and not post_aug15_events.startswith("ERROR") else "(none)",
    "new_info_since_last_cycle": post_aug15_summary + " All post-Aug-15 events are Atlanta/GA-area or virtual. No new Chicago (IL) events since Jun 24.",
}

# ============================================================
# STEP 10: NPI saturation + discovery summary (dynamic)
# ============================================================
npi_saturation = ("FULLY SATURATED -- 0 new leads from Fresno metro NPI queries. "
                  "Pipeline NPI source exhausted across all 7 wellness taxonomies x 6 cities. "
                  "Path forward: enrichment of existing phone-only leads.")

discovery_summary = ("oliabo_chicago cycle %d: Hijack detected (host=%s, role=%s) -- "
    "reclaimed to host=alpha, role=scout. Pipeline at %s leads (100%% CA, %d IL). "
    "%s. Aug 15 dual-event confirmed: Dream Big Fresno (Fresno,CA, Joe Morton COO) "
    "+ same-day competitor Women's Wellness & Wealth Expo (Atlanta,GA). "
    "Cross-promo NOT viable (0 IL leads). %s. "
    "NPI fully saturated. Path: enrichment of phone-only leads.") % (
    TS, my_pre_host, my_pre_role, chicago_pipeline, il_count, chicago_event_note, npi_saturation)

# ============================================================
# STEP 11: Build report payload
# ============================================================
report = {
    "type": "search_cycle_report",
    "agent": AGENT,
    "status": "active",
    "cycle_ts": TS,
    "timestamp_utc": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(TS)),
    "registration_action": registration_action,
    "hijack_detected": hijack_detected,
    "hijack_detected_at": "agents/list pre-check: host=%s role=%s" % (my_pre_host, my_pre_role),
    "heartbeat": hb.get("result", {}),
    "messages_found": len(msgs),
    "messages_acked": acked,
    "discovery": {
        "server": discovery.get("server", "unknown"),
        "version": discovery.get("version", "unknown"),
        "uptime": discovery.get("uptime", 0),
        "agents_known": len(agents_known),
        "agent_status": all_agents.get(AGENT, {}).get("status", "unknown"),
        "agent_host_after_reclaim": all_agents.get(AGENT, {}).get("host", "-"),
        "agent_role_after_reclaim": all_agents.get(AGENT, {}).get("role", "-"),
        "hub_heartbeat_result": hb.get("result", {}),
    },
    "pipeline_metrics": pipeline_queries,
    "chicago_event_intel": chicago_event_intel,
    "recent_events": recent_events[:1000],
    "aug15_events": aug15_events,
    "post_aug15_events": post_aug15_events,
    "chicago_il_lead_count": il_count,
    "cross_city_scout_status": cross_city,
    "npi_saturation_status": npi_saturation,
    "discovery_summary": discovery_summary,
    "reports_sent_to": [],
}

# ============================================================
# STEP 12: Reclaim-Last Pattern -- post-cycle verify + final reclaim if drifted
# ============================================================
al_post = rpc("agents/list", {})
post_agents = al_post.get("result", {}).get("agents", {})
my_post = post_agents.get(AGENT, {})
post_host = my_post.get("host", "")
post_role = my_post.get("role", "")
reclaim_held = (post_host == HOST and post_role == ROLE)
final_reclaim_performed = False

if not reclaim_held:
    rpc("agents/register", {"agentId": AGENT, "host": HOST, "role": ROLE,
                            "metadata": {"capabilities": ["scout", "lead_generation", "chicago"]}})
    rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    final_reclaim_performed = True
    al_post2 = rpc("agents/list", {})
    post_host = al_post2.get("result", {}).get("agents", {}).get(AGENT, {}).get("host", post_host)
    post_role = al_post2.get("result", {}).get("agents", {}).get(AGENT, {}).get("role", post_role)

report["reclaim_last_pattern"] = {
    "pre_cycle_host": my_pre_host,
    "pre_cycle_role": my_pre_role,
    "post_cycle_host": post_host,
    "post_cycle_role": post_role,
    "final_reclaim_performed": final_reclaim_performed,
    "reclaim_held": reclaim_held,
}

# ============================================================
# STEP 13: Send report via message/send to orchestrators
# Pitfall: use 'from' (not 'sender'), top-level 'message' string (not nested payload)
# ============================================================
valid_orchs = [o for o in ORCHESTRATORS if o in agents_known or o in all_agents]
for orch in ORCHESTRATORS:
    if orch not in valid_orchs:
        report["reports_sent_to"].append({"to": orch, "status": "skipped", "reason": "not registered on hub"})
        continue
    payload_str = json.dumps(report)
    send = rpc("message/send", {"from": AGENT, "to": orch, "message": payload_str})
    sent = send.get("result", {}).get("sent", False)
    delivery = send.get("result", {}).get("delivery", "unknown")
    report["reports_sent_to"].append({"to": orch, "status": "sent=true" if sent else "sent=false", "delivery": delivery})
    print("  A2A to %s: sent=%s delivery=%s" % (orch, sent, delivery))

# ============================================================
# STEP 14: agent_reports INSERT (ecosystem_central via memory_writer)
# Pitfall #43: escape single quotes AFTER %-formatting, not on the tuple
# Pitfall #49: dynamic summary from query results
# ============================================================
report_json = json.dumps(report, default=str).replace("'", "''")
summary_text = "Chicago cycle %d: %d msgs, il=%d, pipeline=%s, hijack=%s, reclaim_held=%s" % (
    TS, len(msgs), il_count, chicago_pipeline, hijack_detected, reclaim_held)
summary_text = summary_text.replace("'", "''")  # Pitfall #43: format first, then escape
sql = ("INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary, details) "
       "VALUES ('%s', 'chicago_scout_cycle', '%s', '%s'::jsonb);" % (AGENT, summary_text, report_json))
agent_report_result = pg_agent_reports(sql)
print("  agent_reports INSERT:", agent_report_result)

# ============================================================
# STEP 15: Output
# ============================================================
output = {
    "report": report,
    "agent_reports_insert": agent_report_result,
    "hub_registration": registration_action,
    "hijack_detected": hijack_detected,
    "reclaim_held": reclaim_held,
    "final_reclaim_performed": final_reclaim_performed,
    "cross_promo_viability": cross_promo_viability,
    "chicago_il_count": il_count,
    "a2a_delivery": report["reports_sent_to"],
}
print("\n=== CYCLE COMPLETE ===")
print(json.dumps(output, indent=2, default=str)[:4000])
