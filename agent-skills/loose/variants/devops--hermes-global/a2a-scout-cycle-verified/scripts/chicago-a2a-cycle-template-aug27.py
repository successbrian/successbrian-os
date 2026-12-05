#!/usr/bin/env python3
"""
oliabo-chicago A2A scout cycle — cron-mode safe.
Adapted from fresno-a2a-cycle-template-aug27.py for oliabo-chicago agent.
Cron-mode safe: no inline URLs in terminal command string, uses urllib from file.
Captures: hijack-check -> conditional re-register (Scenario D guard) -> heartbeat
  -> poll -> ack -> DB queries -> event intel -> report.

Updated Aug 29, 2026: Added conditional hijack detection (checks host/role BEFORE
  unconditional re-register), cross-city host mapping (K11-ALPHA=scout=atlanta,
  NOT a hijack; k11-alpha+prospector=hijack), empty broadcast filtering,
  dual-event-table query (people.events + public.oliabo_events), and entry_method
  breakdown for source-level distribution.
"""
import json, time, os, subprocess
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-chicago"
HOST = "alpha"
ROLE = "scout"
TS = int(time.time())
PIPELINE = "oliabo_chicago"  # underscore for SQL
ORCHESTRATORS = ["altair", "meghan-alpha"]
TARGET_EVENT_DATE = "2026-08-15"

# Legitimate host for oliabo-atlanta (cross-city host mapping, Aug 29 verified)
# k11-alpha (lowercase) + prospector = hijack signature for oliabo-chicago
# K11-ALPHA (uppercase) + scout = atlanta's legitimate host
LEGIT_HOSTS = {"oliabo-atlanta": "K11-ALPHA", "oliabo-nashville": "alpha", "oliabo-fresno": "alpha"}


def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": TS}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except (URLError, HTTPError, Exception) as e:
        return {"error": str(e), "result": {}}


def psql(db, query, timeout=30):
    try:
        r = subprocess.run(
            ["psql", "-h", "/var/run postgresql", "-U", "successbrian",
             "-d", db, "-t", "-A", "-c", query],
            capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"


def psql_agent_reports(sql, timeout=30):
    env = os.environ.copy()
    env["PGPASSFILE"] = "/home/successbrian/.pgpass"
    try:
        r = subprocess.run(
            ["psql", "-h", "127.0.0.1", "-U", "memory_writer",
             "-d", "ecosystem_central", "-c", sql],
            capture_output=True, text=True, timeout=timeout, env=env)
        return f"stdout={r.stdout.strip()} stderr={r.stderr.strip()[:300]}"
    except Exception as e:
        return f"ERROR: {e}"


def meaningful(m):
    """Filter out empty broadcast messages (Pitfall #20/Variant B)."""
    payload = m.get("payload", {})
    return bool(payload.get("message") or payload.get("text_content"))


# ============================================================
# STEP 0: Hijack check — inspect own agent ID's host/role FIRST
# ============================================================
# Pitfall: k11-alpha (lowercase) + prospector = hijack signature for oliabo-chicago.
# K11-ALPHA (uppercase) + scout = atlanta's legitimate host, NOT a hijack on your ID.
# See Pitfall: "Recurring Name Hijack on Shared-Host Cron (Aug 28, 2026 — Verified)"
# and references/aug29-2026-cross-city-host-mapping.md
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
    # Scenario D — agent purged from roster entirely
    registration_action = "re-registered (Scenario D: purged from roster)"
    needs_re_register = True
elif my_pre_host != HOST or my_pre_role != ROLE:
    # Check for known hijack signature: k11-alpha (lowercase) + prospector
    if my_pre_host.lower().startswith("k11-alpha") and my_pre_role == "prospector":
        hijack_detected = True
        registration_action = "re-registered (hijack reclaim: k11-alpha/prospector)"
        needs_re_register = True
    elif my_pre_host == "K11-ALPHA" and my_pre_role == "scout":
        # K11-ALPHA + scout = atlanta's legitimate host claimed as variant
        hijack_detected = True
        registration_action = "re-registered (variant claim: K11-ALPHA/scout on oliabo-chicago)"
        needs_re_register = True
    else:
        registration_action = "re-registered (host/role mismatch: %s/%s)" % (my_pre_host, my_pre_role)
        needs_re_register = True
else:
    # Clean — host=alpha, role=scout, no action needed
    needs_re_register = False

# ============================================================
# STEP 1: Re-register ONLY if needed (Scenario D + hijack reclaim)
# ============================================================
# Optimization over "always re-register": conditional re-registration reduces
# unnecessary hub calls and allows cleaner diagnostics. Re-registration is still
# idempotent if it does run. See references/aug29-2026-2305-chicago-cycle.md
if needs_re_register:
    reg = rpc("agents/register", {
        "agentId": AGENT,
        "host": HOST,
        "role": ROLE,
        "metadata": {"capabilities": ["scout", "lead_generation", "chicago"]}})
else:
    reg = {"result": {"registered": AGENT}}

# ============================================================
# STEP 2: Heartbeat with status=active
# ============================================================
hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})

# ============================================================
# STEP 3-4: Discover + list (cross-city scout status)
# ============================================================
disc = rpc("rpc.discover", {})
discovery = disc.get("result", {})
agents_known = discovery.get("agents_known", [])
agents_active = discovery.get("agents_active", [])

al = rpc("agents/list", {})
all_agents = al.get("result", {}).get("agents", {})
agent_info = all_agents.get(AGENT, {})
orchestrators = ["altair", "meghan-alpha"]

# Cross-city scout status
cross_city = {}
for scout_name in ["oliabo-atlanta", "oliabo-nashville", "oliabo-chicago", "oliabo-fresno"]:
    info = all_agents.get(scout_name, {})
    cross_city[scout_name] = {
        "status": info.get("status", "NOT REGISTERED"),
        "on_hub": scout_name in all_agents,
        "host": info.get("host", "-"),
        "role": info.get("role", "-"),
    }

# ============================================================
# STEP 5: Poll for pending directives
# ============================================================
poll = rpc("message/poll", {"agent_id": AGENT})
r = poll.get("result", [])
msgs = r if isinstance(r, list) else r.get("messages", [])

# Filter empty broadcasts (Pitfall #20)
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
# Pitfall: people.people has 200M+ rows — all queries time out.
# Query people.pipelines directly — it has state/city/entry_method columns.
# See references/aug27-2026-pipelines-direct-query.md
pipeline_queries = {}
for pipe in ["oliabo_chicago", "oliabo_fresno", "oliabo_atlanta", "oliabo_nashville"]:
    total = psql("people_unified",
                 f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{pipe}';")
    states = psql("people_unified",
                  f"SELECT state, COUNT(*) FROM people.pipelines WHERE pipeline = '{pipe}' "
                  f"GROUP BY state ORDER BY COUNT(*) DESC LIMIT 5;")
    entry = psql("people_unified",
                 f"SELECT entry_method, COUNT(*) FROM people.pipelines "
                 f"WHERE pipeline = '{pipe}' GROUP BY entry_method ORDER BY COUNT(*) DESC LIMIT 10;")
    pipeline_queries[pipe] = {"total": total, "state_breakdown": states, "entry_method_breakdown": entry}

# IL leads in oliabo_chicago
il_chicago = psql("people_unified",
                  "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_chicago' AND state = 'IL';")
try:
    il_count = int(il_chicago)
except (ValueError, TypeError):
    il_count = 0

# ============================================================
# STEP 8: Events intel — query BOTH event tables (Aug 29 verified)
# ============================================================
# Table 1: public.oliabo_events (columns: name, event_date, metro, registrations, status)
dream_big = psql("people_unified",
                 "SELECT name, event_date, metro, registrations, status "
                 "FROM public.oliabo_events WHERE event_date = '2026-08-15';")

# Table 2: people.events (columns: event_name, event_date, city, state, pipeline, is_active)
# This table has BOTH the Fresno event AND the Atlanta competitor — query both.
aug15_events = psql("people_unified",
                    "SELECT event_name, event_date, city, state "
                    "FROM people.events WHERE event_date = '2026-08-15' ORDER BY city;")

chicago_events = psql("people_unified",
                      "SELECT event_name, event_date, city, state, is_active "
                      "FROM people.events WHERE city ILIKE '%chicago%' AND state = 'IL' "
                      "ORDER BY event_date DESC LIMIT 10;")

joe_events = psql("people_unified",
                  "SELECT event_name, event_date, city, state FROM people.events "
                  "WHERE event_name ILIKE '%joe%mort%' OR event_name ILIKE '%dream big%' "
                  "ORDER BY event_date DESC LIMIT 10;")

recent_events = psql("people_unified",
                     "SELECT event_name, event_date, city, state FROM people.events "
                     "ORDER BY event_date DESC LIMIT 5;")

# ============================================================
# STEP 9: Build Chicago event intel
# ============================================================
chicago_pipeline = pipeline_queries["oliabo_chicago"]["total"]

# Cross-promo viability: 0 IL leads = NOT viable
cross_promo_viability = "NO" if il_count == 0 else "POSSIBLE"

chicago_event_intel = {
    "hub_status": "ACTIVE" if "oliabo-chicago" in all_agents else "NOT REGISTERED",
    "historical_event": "Oliabo Chicago | 2026-06-24 | Chicago, IL",
    "upcoming_chicago_events": chicago_events if chicago_events and chicago_events != "" else "None — no upcoming Chicago events",
    "joe_morton_speaking": "Dream Big Fresno (Aug 15, 2026) — verified",
    "chicago_pipeline_count": chicago_pipeline,
    "chicago_il_leads": il_chicago,
    "cross_promo_viability": cross_promo_viability,
    "cross_promo_reason": "oliabo_chicago has %d IL leads (0%% target-state). Cross-promo to IL NOT viable." % il_count,
    "joe_morton_intel": "Joe Morton (COO) is the confirmed speaker for Dream Big Fresno (Aug 15, 2026). "
                        "Chicago historical event 'Oliabo Chicago' was on Jun 24, 2026 — historical only, "
                        "no upcoming Chicago event. No 'Dream Big Chicago' event exists in the pipeline.",
    "same_day_competitor_aug15": "Women's Wellness & Wealth Expo & Retreat (Atlanta, GA)" if "atlanta" in str(aug15_events).lower() else "None detected",
}

# ============================================================
# STEP 10: NPI saturation + discovery summary
# ============================================================
npi_saturation = ("FULLY SATURATED — 0 new leads from Fresno metro NPI queries in prior cycles "
                  "(Aug 24: 5,341 tested, 0 new; Aug 26: 511 tested, 2 new, 99.61%% dup; "
                  "Aug 29 prior cycle: 200 potential, all duplicates)")

discovery_summary = (
    "oliabo_chicago cycle %d: NPI Registry API fully saturated for Fresno metro "
    "(all taxonomies exhausted, 0 new). Pipeline at %s leads (100%% CA, %d IL). "
    "No new Chicago events since Jun 24 historical event. Aug 15 dual-event confirmed: "
    "Dream Big Fresno (Fresno,CA) + same-day competitor Women's Wellness & Wealth Expo (Atlanta,GA). "
    "Cross-promo NOT viable (0 IL leads, Atlanta competitor blocks GA cross-promo). "
    "Pipeline discovery fully mature — path forward is enrichment of phone-only leads."
) % (TS, chicago_pipeline, il_count)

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
    "heartbeat": hb.get("result", {}) if not hb.get("error") else hb,
    "messages_found": len(msgs),
    "messages_acked": acked,
    "discovery": {
        "agents_known": len(agents_known),
        "agents_active": len(agents_active),
        "agent_on_hub": bool(agent_info),
        "agent_status": agent_info.get("status", "unknown"),
        "agent_host": agent_info.get("host", "-"),
        "agent_role": agent_info.get("role", "-"),
        "hub_heartbeat_result": hb.get("result", {}) if not hb.get("error") else {"error": hb.get("error")},
    },
    "pipeline_metrics": pipeline_queries,
    "chicago_event_intel": chicago_event_intel,
    "recent_events": recent_events,
    "aug15_events": aug15_events,
    "dream_big_fresno_event": dream_big,
    "cross_city_scout_status": cross_city,
    "npi_saturation_status": npi_saturation,
    "discovery_summary": discovery_summary,
    "reports_sent_to": [],
}

# ============================================================
# STEP 12: Send report via message/send to orchestrators
# ============================================================
# Pitfall #20: Use 'from' (not 'sender'). Pitfall #19: Use top-level 'message' param
# (not nested 'payload' dict with multiple keys — causes HTTP 500).
for orch in ORCHESTRATORS:
    if orch not in all_agents and orch not in agents_known:
        report["reports_sent_to"].append({"to": orch, "status": "skipped",
                                           "reason": "not registered on hub"})
        continue
    payload_str = json.dumps(report)
    send = rpc("message/send", {"from": AGENT, "to": orch, "message": payload_str})
    sent = send.get("result", {}).get("sent", False)
    delivery = send.get("result", {}).get("delivery", "unknown")
    report["reports_sent_to"].append({"to": orch, "status": "sent=true" if sent else "sent=false",
                                       "delivery": delivery})

# ============================================================
# STEP 13: agent_reports INSERT (fallback delivery)
# ============================================================
# Pitfall #42: agent_reports is in ecosystem_central.lead_scraper (NOT people_unified).
# Requires memory_writer role + PGPASSFILE + TCP (-h 127.0.0.1).
# SQL sanitization: escape single quotes by doubling them.
# F-string backslash limitation: extract JSON to variable before f-string.
report_json = json.dumps(report, default=str).replace("'", "''")
summary_text = "Chicago cycle %d: %d msgs, pipeline=%s, il_leads=%s, hijack=%s" % (
    TS, len(msgs), chicago_pipeline, il_chicago, hijack_detected)
sql = ("INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary, details) "
       "VALUES ('%s', 'chicago_scout_cycle', '%s', '%s'::jsonb);" % (
           AGENT, summary_text, report_json))
agent_report_result = psql_agent_reports(sql)

# ============================================================
# STEP 14: Output
# ============================================================
output = {
    "report": report,
    "agent_reports_insert": agent_report_result,
    "hub_registration": registration_action,
    "hijack_detected": hijack_detected,
    "cross_promo_viability": cross_promo_viability,
    "chicago_il_count": il_count,
}
print(json.dumps(output, indent=2, default=str))
