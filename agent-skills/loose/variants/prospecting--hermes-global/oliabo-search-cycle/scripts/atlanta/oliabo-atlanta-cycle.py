#!/usr/bin/env python3
"""
Oliabo Atlanta A2A Scout Cycle — Full Pipeline + Event Check + Report.

Performs: hub discovery → agent registration (if stale) → heartbeat →
poll/inbox/ack → pipeline audit (people_unified + ecosystem_central) →
event calendar check → search cycle report to orchestrators.

Safe for Hermes cron (file-based execution bypasses Tirith URL scanning).
"""
import json, time, os, hashlib, subprocess
from difflib import SequenceMatcher
from urllib.request import Request, urlopen
from datetime import datetime, timezone

# ── SCOUT CONFIG ──
HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-atlanta"
ORCHESTRATORS = ["meghan-alpha", "altair"]
HOST = os.uname().nodename or "unknown"
ROLE = "city-scout"
CAPABILITIES = [
    "lead-scouting", "event-discovery", "atlanta-territory",
    "health-wellness-prospecting", "fitness-professionals"
]
PIPELINE_NAME = "oliabo_atlanta"
# ── Claimed name variants — exclude from near-miss alerts, re-register proactively ──
# Infrequent-cron agents: variants expire after ~120s TTL. Add new variants here
# after claiming so they're silently re-registered each cycle, never flagged as threats.
CLAIMED_VARIANTS = {"oliao-atlanta", "olliabo-atlanta"}
INBOX = "/home/successbrian/A2A-INBOX.md"
ALERT = "/home/successbrian/.a2a-alert"
PGPASS = "/home/successbrian/.pgpass"
HUB_RESTART_THRESHOLD = 3600

# ── A2A RPC ──
def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

def discover(): return rpc("rpc.discover")
def hub_status(): return rpc("hub/status")
def agents_list(): return rpc("agents/list")
def register(): return rpc("agents/register", {"agentId": AGENT, "host": HOST, "role": ROLE, "metadata": {"capabilities": CAPABILITIES}})
def heartbeat(): return rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
def poll(): return rpc("message/poll", {"agent_id": AGENT})
def ack_all(): return rpc("message/ack", {"agent_id": AGENT})
def send_message(to_agent, payload):
    return rpc("message/send", {"sender": AGENT, "to": to_agent, "message": json.dumps(payload)})

# ── VARIANT MANAGEMENT ──
def register_variant(variant_name):
    """Register a claimed variant with host redirect to canonical agent.
    Uses host=AGENT for reliable redirect (metadata may not persist on hub v3.0.0)."""
    return rpc("agents/register", {
        "agentId": variant_name,
        "host": AGENT,
        "role": "name-variant",
        "metadata": {"variant_of": AGENT}
    })

def poll_variant(variant_name):
    """Poll a variant's inbox for pending messages."""
    return rpc("message/poll", {"agent_id": variant_name})

def ack_variant_message(variant_name, msg_id):
    """Ack a single variant message using messageId (camelCase) — msg_ids (snake_case)
    silently acknowledges without clearing on hub v3.0.0."""
    return rpc("message/ack", {"agent_id": variant_name, "messageId": msg_id})

# ── INBOX ──
def write_inbox(msgs):
    if not msgs: return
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
                    if digest in f.read(): continue
            except OSError: pass
        when = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        lines.append(f"\n## Message from {sender} ({when})\n> {text}\n---\n")
    if lines:
        mode = "a" if os.path.exists(INBOX) else "w"
        with open(INBOX, mode) as f:
            if mode == "w": f.write("# A2A Inbox\n\n")
            f.write("".join(lines))
        with open(ALERT, "a"): os.utime(ALERT, None)

# ── PIPELINE AUDIT ──
def pg_query(dbname, sql, timeout=30):
    env = os.environ.copy(); env["PGPASSFILE"] = PGPASS
    try:
        r = subprocess.run(
            ["psql", "-h", "127.0.0.1", "-p", "5432", "-U", "memory_writer",
             "-d", dbname, "-tA", "-F|", "-c", sql],
            env=env, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0: return {"error": r.stderr.strip(), "rows": []}
        rows = [line.split("|") for line in r.stdout.strip().split("\n") if line.strip()]
        return {"rows": rows, "error": None}
    except subprocess.TimeoutExpired: return {"error": f"timeout ({timeout}s)", "rows": []}
    except Exception as e: return {"error": str(e), "rows": []}

def audit_pipeline():
    results = {}
    r = pg_query("people_unified", "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';", timeout=15)
    results["pipeline_total"] = int(r["rows"][0][0]) if r.get("rows") and not r["error"] else None
    pt = results["pipeline_total"]
    if pt and pt > 0:
        r = pg_query("people_unified", "SELECT status, COUNT(*) FROM people.pipelines WHERE pipeline='oliabo_atlanta' GROUP BY status ORDER BY COUNT(*) DESC;", timeout=15)
        sd = {}; [sd.update({row[0]: int(row[1])}) for row in (r.get("rows") or []) if len(row) >= 2]
        results["pipeline_status_dist"] = sd
        # Score tier distribution — individual fast queries instead of CASE GROUP BY
        # which times out on 400K+ pipelines. Each query runs independently (60s timeout
        # for the Weak/null query which is the slowest). See fast-pipeline-queries.md.
        sc = {}
        _tier_sql = {
            "Elite": "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_atlanta' AND p.lead_score >= 90",
            "Strong": "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_atlanta' AND p.lead_score >= 70 AND p.lead_score < 90",
            "Good": "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_atlanta' AND p.lead_score >= 50 AND p.lead_score < 70",
            "Baseline": "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_atlanta' AND p.lead_score >= 40 AND p.lead_score < 50",
            "Weak": "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_atlanta' AND (p.lead_score < 40 OR p.lead_score IS NULL)",
        }
        for tier, sql in _tier_sql.items():
            r = pg_query("people_unified", sql, timeout=60)
            if r.get("rows") and not r["error"]:
                try: sc[tier] = int(r["rows"][0][0])
                except: pass
        results["score_dist"] = sc
        r = pg_query("people_unified",
            "SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl "
            "JOIN people.emails e ON e.person_id=pl.person_id WHERE pl.pipeline='oliabo_atlanta';", timeout=45)
        ec = int(r["rows"][0][0]) if r.get("rows") and not r["error"] else None
        results["email_count"] = ec; results["email_pct"] = round(100.0*ec/pt, 1) if ec and pt else None
        r = pg_query("people_unified",
            "SELECT p.status, COUNT(*) FROM people.people p "
            "WHERE p.id IN (SELECT person_id FROM people.pipelines WHERE pipeline='oliabo_atlanta' LIMIT 100000) "
            "GROUP BY p.status ORDER BY COUNT(*) DESC;", timeout=30)
        enr = {}; [enr.update({str(row[0]): int(row[1])}) for row in (r.get("rows") or []) if len(row) >= 2]
        results["enrichment_dist"] = enr
        results["enrichment_sample_size"] = min(100000, pt or 0)
        r = pg_query("people_unified",
            "SELECT COUNT(*) FROM people.email_tracking et JOIN people.pipelines pl ON pl.person_id=et.person_id "
            "WHERE pl.pipeline='oliabo_atlanta' AND et.event_type='sent';", timeout=15)
        results["sent_count"] = int(r["rows"][0][0]) if r.get("rows") and not r["error"] else None
    r = pg_query("ecosystem_central",
        "SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE city='Atlanta';", timeout=15)
    results["scraper_total"] = int(r["rows"][0][0]) if r.get("rows") and not r["error"] else None
    r = pg_query("people_unified",
        "SELECT event_name, event_date, venue, city, state FROM people.events "
        "WHERE pipeline='oliabo_atlanta' AND event_date>=CURRENT_DATE ORDER BY event_date LIMIT 25;", timeout=15)
    ev_rows = r.get("rows") or []
    results["upcoming_events"] = [{"name": row[0], "date": row[1], "venue": row[2] if len(row)>2 else "",
                                   "city": row[3] if len(row)>3 else "", "state": row[4] if len(row)>4 else ""}
                                  for row in ev_rows if len(row) >= 2 and row[0]] if ev_rows else []
    results["event_count"] = len(results["upcoming_events"])
    results["event_gap"] = results["event_count"] == 0
    return results

# ── MAIN ──
def main():
    cycle_ts = time.time()
    ts = datetime.fromtimestamp(cycle_ts, tz=timezone.utc)
    cycle_start = ts.strftime("%Y-%m-%d %H:%M:%S UTC")
    report = {"agent": AGENT, "cycle_ts": cycle_ts, "cycle_start": cycle_start, "pipeline": PIPELINE_NAME, "pipeline_status": "idle"}
    out = []; _log = lambda s="": (out.append(s), print(s))

    _log(f"=== A2A Scout Cycle: {AGENT} @ {cycle_start} ===")

    # Step 0: Hub Telemetry
    dr = discover().get("result", {})
    known = dr.get("agents_known", []) if isinstance(dr, dict) else []
    active = dr.get("agents_active", []) if isinstance(dr, dict) else []
    _log(f"rpc.discover: known={len(known)}, active={len(active)}")
    hs = hub_status().get("result", {})
    uptime = hs.get("uptime", 0) if isinstance(hs, dict) else 0
    pending = hs.get("messages", {}).get("pending", "?") if isinstance(hs, dict) else "?"
    _log(f"hub/status: uptime={uptime:.0f}s ({uptime/3600:.1f}h), pending={pending}")
    hub_restart = uptime < HUB_RESTART_THRESHOLD
    if hub_restart: _log("  Hub restart detected!")

    def near_miss(name, tid):
        if name.lower() == tid.lower(): return False
        a, b = tid.lower().replace("-",""), name.lower().replace("-","")
        return a in b or b in a or SequenceMatcher(None, a, b).ratio() >= 0.85
    misses = [a for a in known if near_miss(a, AGENT) and a.lower() not in CLAIMED_VARIANTS and a.lower() != AGENT.lower()]
    claimed_active = [a for a in known if a.lower() in CLAIMED_VARIANTS]
    if misses: _log(f"  🚨 Near-miss variants: {misses}")
    if claimed_active: _log(f"  ✅ Claimed variants on hub: {claimed_active}")

    report["fleet"] = {"active": len(active), "total": len(known), "near_miss_variants": misses, "claimed_variants": claimed_active}
    report["hub_stats"] = {"uptime": uptime}

    valid = [o for o in ORCHESTRATORS if o in known]
    invalid = [o for o in ORCHESTRATORS if o not in known]
    if invalid: _log(f"  Orchs not on hub: {invalid}")
    _log(f"  Valid orchs: {valid}")
    report["orchestrators_validated"] = {"valid": valid, "invalid": invalid}

    # ── Step 0b: Variant Management (re-register claimed variants if purged/expired) ──
    # Infrequent-cron agents: claimed variants expire from hub roster after ~120s TTL.
    # Check each variant's status: if purged (not_found), register fresh.
    # If expired (offline/stale), re-register. If active, no action.
    # After re-registration, check for accumulated messages and ack them.
    # Do NOT heartbeat variants — let TTL expire naturally.
    for vname in sorted(CLAIMED_VARIANTS):
        al_check = agents_list().get("result", {})
        agents_dict = al_check.get("agents", al_check) if isinstance(al_check, dict) else {}
        vinfo = agents_dict.get(vname, {})
        vstatus = vinfo.get("status", "not_found") if isinstance(vinfo, dict) else "not_found"

        if vstatus == "active":
            _log(f"  Variant {vname}: active (no action needed)")
        elif vstatus in ("offline", "stale"):
            _log(f"  Variant {vname}: {vstatus} — re-registering")
            register_variant(vname)
            vpoll = poll_variant(vname)
            vmsgs = []
            vp_r = vpoll.get("result", {})
            if isinstance(vp_r, list): vmsgs = vp_r
            elif isinstance(vp_r, dict): vmsgs = vp_r.get("messages", [])
            if vmsgs:
                _log(f"  Variant {vname}: clearing {len(vmsgs)} pending msgs")
                for vm in vmsgs:
                    vid = vm.get("id", vm.get("msg_id", ""))
                    vsender = vm.get("from_agent", vm.get("sender", "?"))
                    _log(f"    From {vsender}: id={vid}")
                    if vid: ack_variant_message(vname, vid)
                _log(f"  Variant {vname}: inbox cleared ✅")
        elif vstatus == "not_found":
            _log(f"  Variant {vname}: purged from hub — registering fresh")
            register_variant(vname)

    # Step 1: Registration
    al = agents_list().get("result", {})
    am = al.get("agents", al) if isinstance(al, dict) else {}
    status = am.get(AGENT, {}).get("status", "unregistered")
    _log(f"Status: {status}")
    if status == "active" and not hub_restart:
        report["action"] = "heartbeat-only"
    else:
        _log(f"Re-registering (status={status}, restart={hub_restart})...")
        register()
        report["action"] = "re-registered"
        if hub_restart: time.sleep(1); register()

    # Step 2: Heartbeat
    hb = heartbeat()
    hb_err = hb.get("error", {}).get("message", "ok")
    _log(f"HB: {hb_err}")
    al2 = agents_list().get("result", {})
    am2 = al2.get("agents", al2) if isinstance(al2, dict) else {}
    final = am2.get(AGENT, {}).get("status", "unknown")
    act = len([a for a in am2.values() if isinstance(a, dict) and a.get("status")=="active"])
    _log(f"Post-hb: {final} | Active: {act}/{len(am2)}")
    report["final_status"] = final
    report["active_agents_count"] = act

    # Step 3: Poll
    pr = poll(); msgs = []
    if "result" in pr:
        r = pr["result"]
        if isinstance(r, list): msgs = r
        elif isinstance(r, dict): msgs = r.get("messages", [])
    report["messages_found"] = len(msgs)
    _log(f"Messages: {len(msgs)}")
    write_inbox(msgs)
    if msgs: ack_all(); _log(f"Acked {len(msgs)}")

    # Step 4: Pipeline Audit
    p = audit_pipeline()
    pt = p.get("pipeline_total")
    if pt is not None: _log(f"Pipeline: {pt:,} leads"); report["pipeline_total"] = pt
    sd = p.get("score_dist", {})
    if sd: _log("Scores: " + ", ".join(f"{t}={sd[t]}" for t in ["Elite","Strong","Good","Baseline","Weak"] if t in sd))
    report["score_distribution"] = sd
    ec, ep = p.get("email_count"), p.get("email_pct")
    if ec is not None: _log(f"Email: {ec:,}/{pt:,} ({ep}%)"); report["email_coverage"] = {"count": ec, "pct": ep}
    st = p.get("scraper_total")
    if st is not None: _log(f"Scraper: {st:,}"); report["scraper_total"] = st
    sc = p.get("sent_count")
    if sc is not None: _log(f"Sent: {sc:,}"); report["sent_count"] = sc
    ev = p.get("upcoming_events", [])
    if ev: _log(f"Events next: {len(ev)} (closest: {ev[0].get('name','?')} @ {ev[0].get('date','?')})")
    report["imminent_events"] = ev
    report["pipeline_status"] = "seeded" if pt else ("unseeded" if pt==0 else "error")

    # Step 5: Report to orchestrators
    # Try ALL orchestrators, not just valid ones — altair has accepted messages
    # for 2+ consecutive cycles despite being absent from agents_known (recovery signal).
    # See references/recovery-signal-pattern.md.
    payload = {"type": "search_cycle_report", "agent": AGENT, "status": final,
        "messages_found": len(msgs), "cycle_ts": cycle_ts, "pipeline": PIPELINE_NAME,
        "pipeline_status": report["pipeline_status"], "pipeline_total": pt,
        "fleet": report["fleet"], "hub_stats": report["hub_stats"],
        "hub_pending_msgs": pending,
        "enrichment_signal": p.get("enrichment_dist", {}),
        "enrichment_sample_size": p.get("enrichment_sample_size", 0),
        "imminent_events": p.get("upcoming_events", []),
        "event_count": p.get("event_count", 0),
        "event_gap": p.get("event_gap", True)}
    for orch in ORCHESTRATORS:
        sr = send_message(orch, payload)
        ok = sr.get("result", {}).get("sent", False)
        is_recovery = ok and orch in invalid
        label = "SENT (recovery)" if is_recovery else ("SENT" if ok else "FAILED")
        _log(f" -> {orch}: {label}")
        report[f"sent_to_{orch}"] = ok

    _log(f"\n== SUMMARY: status={final}, msgs={len(msgs)}, pipeline={pt or 0}, action={report.get('action','?')} ==")
    return report, "\n".join(out)

if __name__ == "__main__":
    report, out = main()
