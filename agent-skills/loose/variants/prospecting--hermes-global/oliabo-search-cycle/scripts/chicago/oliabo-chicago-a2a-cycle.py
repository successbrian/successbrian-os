#!/usr/bin/env python3
"""
A2A Scout Cycle — oliabo-chicago (CANONICAL).
Performs: register-check → (re-register if stale) → heartbeat → poll →
inbox-write → ack → pipeline SQL → fleet-health → structured report.

Safe for cron-mode Hermes execution (all hub URLs live in file body, not command string).

SYNC POLICY: This file is the canonical source. When cycle logic changes,
update this file and mirror the change to
  references/chicago/oliabo-chicago-a2a-cycle.py
for convenience when running from the skill references directory.
"""
import json, time, os, hashlib, subprocess
from difflib import SequenceMatcher
from urllib.request import Request, urlopen

# ── CONFIG ────────────────────────────────────────────────────────────────
HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-chicago"
ORCHESTRATORS = ["meghan-alpha"]
FALLBACK_ORCHESTRATORS = ["altair"]
HOST = os.uname().nodename or "unknown"
ROLE = "city-scout"
CAPABILITIES = [
    "lead-scouting", "event-discovery", "chicago-territory",
    "health-wellness-prospecting", "oliabo"
]
CLAIMED_VARIANTS = []
PIPELINE = "oliabo_chicago"
PGHOST = "127.0.0.1"
PGPORT = "5432"
PGUSER = "memory_writer"
PGPASS = "/home/successbrian/.pgpass"
INBOX = "/home/successbrian/A2A-INBOX.md"
ALERT = "/home/successbrian/.a2a-alert"
# ──────────────────────────────────────────────────────────────────────────

def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

def pg(db, sql, timeout=30):
    env = os.environ.copy()
    env["PGPASSFILE"] = PGPASS
    cmd = ["psql", "-h", PGHOST, "-p", PGPORT, "-U", PGUSER,
           "-d", db, "-tA", "-F|", "-c", sql]
    try:
        r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            return {"rows": [], "error": r.stderr.strip() or f"exit {r.returncode}"}
        out = r.stdout.strip()
        if not out:
            return {"rows": [], "error": None}
        rows = [line.split("|") for line in out.split("\n") if line.strip()]
        return {"rows": rows, "error": None}
    except subprocess.TimeoutExpired:
        return {"rows": [], "error": "timeout"}
    except Exception as e:
        return {"rows": [], "error": str(e)}

def check_agents_list():
    result = rpc("agents/list")
    agents_data = result.get("result", {})
    if isinstance(agents_data, dict) and "agents" in agents_data:
        return agents_data["agents"]
    return agents_data if isinstance(agents_data, dict) else {}

def register():
    return rpc("agents/register", {
        "agentId": AGENT, "host": HOST, "role": ROLE,
        "metadata": {"capabilities": CAPABILITIES}
    })

def heartbeat():
    return rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})

def poll_messages():
    return rpc("message/poll", {"agent_id": AGENT})

def ack_all():
    return rpc("message/ack", {"agent_id": AGENT})

def send_message(to_agent, payload):
    return rpc("message/send", {
        "sender": AGENT, "to": to_agent,
        "message": json.dumps(payload)
    })

def is_near_miss(name, agent_id):
    if name.lower() == agent_id.lower():
        return False
    a = agent_id.lower().replace("-", "")
    b = name.lower().replace("-", "")
    if a in b or b in a:
        return True
    return SequenceMatcher(None, a, b).ratio() >= 0.85

def write_inbox(msgs):
    if not msgs:
        return
    lines = []
    for m in msgs:
        sender = m.get("sender", "unknown")
        payload = m.get("payload", {})
        text = payload.get("message", json.dumps(payload))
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

def run_pipeline_sql():
    results = {}
    pg_errors = []

    def _query(name, db, sql, timeout=30):
        r = pg(db, sql, timeout=timeout)
        if r["error"]:
            pg_errors.append(f"{name}: {r['error']}")
            print(f"  ⚠️  {name}: PG ERROR — {r['error']}")
            return "err"
        if not r["rows"]:
            print(f"  ⚠️  {name}: no rows returned")
            return "err"
        return int(r["rows"][0][0])

    results["pipeline_total"] = _query(
        "pipeline_count", "people_unified",
        f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{PIPELINE}';")

    results["sent_count"] = _query(
        "sent_count", "people_unified",
        f"SELECT COUNT(*) FROM people.email_tracking et "
        f"WHERE EXISTS (SELECT 1 FROM people.pipelines pe "
        f"  WHERE pe.person_id = et.person_id AND pe.pipeline = '{PIPELINE}');",
        timeout=60)

    # Enrichment — multi-row status breakdown
    r = pg("people_unified",
        f"SELECT p.status, COUNT(*) as cnt FROM people.people p "
        f"WHERE p.id IN (SELECT person_id FROM people.pipelines "
        f"  WHERE pipeline = '{PIPELINE}' LIMIT 100000) "
        f"GROUP BY p.status ORDER BY cnt DESC;",
        timeout=60)
    if r["error"]:
        pg_errors.append(f"enrichment: {r['error']}")
        print(f"  ⚠️  enrichment: PG ERROR — {r['error']}")
        results["enrichment_signal"] = {}
    elif r["rows"]:
        enrichment = {row[0]: int(row[1]) for row in r["rows"] if len(row) >= 2}
        meaningful = sum(v for k, v in enrichment.items()
                        if any(mk in str(k).lower() for mk in ["enriched", "verified", "migrated", "discovered"]))
        total = sum(enrichment.values())
        enrichment["_meaningful"] = meaningful
        enrichment["_meaningful_pct"] = round(100.0 * meaningful / total, 1) if total else 0
        enrichment["_sample"] = total
        results["enrichment_signal"] = enrichment
    else:
        results["enrichment_signal"] = {}

    results["scraper_total"] = _query(
        "scraper_total", "ecosystem_central",
        "SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE city ILIKE 'chicago%';")

    results["source_diversity"] = _query(
        "source_diversity", "ecosystem_central",
        "SELECT COUNT(DISTINCT source) FROM lead_scraper.oliabo_leads WHERE city ILIKE 'chicago%';")

    r = pg("people_unified",
        f"SELECT event_name, event_date, venue FROM people.events "
        f"WHERE pipeline = '{PIPELINE}' AND event_date >= CURRENT_DATE ORDER BY event_date;")
    if r["error"]:
        pg_errors.append(f"events: {r['error']}")
        print(f"  ⚠️  events: PG ERROR — {r['error']}")
        results["events_in_db"] = 0
        results["upcoming_events"] = []
    elif r["rows"]:
        results["events_in_db"] = len(r["rows"])
        results["upcoming_events"] = [
            {"name": row[0], "date": row[1], "venue": row[2] if len(row) >= 3 else ""}
            for row in r["rows"]
        ]
    else:
        results["events_in_db"] = 0
        results["upcoming_events"] = []

    results["_pg_errors"] = pg_errors
    if pg_errors:
        print(f"  ⚠️  {len(pg_errors)} PG error(s) this cycle")
    return results

def main():
    cycle_ts = time.time()
    cycle_start = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(cycle_ts))
    report = {"agent": AGENT, "cycle_ts": cycle_ts, "cycle_start": cycle_start}
    print(f"=== A2A CYCLE: {AGENT} @ {cycle_start} ===")

    # Step 0: Fleet discovery
    discover = rpc("rpc.discover")
    dr = discover.get("result", {})
    known = dr.get("agents_known", []) if isinstance(dr, dict) else []
    active = dr.get("agents_active", []) if isinstance(dr, dict) else []
    print(f"  Fleet: {len(known)} known, {len(active)} active")
    oliabo_variants = [a for a in known if "oliabo" in a.lower()]
    claimed_set = set(v.lower() for v in CLAIMED_VARIANTS)
    near_misses = [a for a in known if a.lower() not in claimed_set and is_near_miss(a, AGENT)]
    valid_orchs = [o for o in ORCHESTRATORS + FALLBACK_ORCHESTRATORS if o in known]

    hs = rpc("hub/status")
    hs_r = hs.get("result", {})
    if isinstance(hs_r, dict):
        pending = hs_r.get("messages", {}).get("pending", "?")
        uptime = hs_r.get("uptime", 0)
        total_hs = hs_r.get("agents", {}).get("total", "?")
        active_hs = hs_r.get("agents", {}).get("active", "?")
    else:
        pending, uptime, total_hs, active_hs = "?", 0, "?", "?"
    print(f"  Hub: {uptime/3600:.1f}h up, {pending} pending, {active_hs}/{total_hs} active")
    report["fleet"] = {"known": len(known), "active": len(active),
                       "oliabo": oliabo_variants, "near_misses": near_misses}
    report["hub_stats"] = {"uptime": uptime, "pending": pending}

    # Variant audit
    if near_misses:
        print(f"  ⚠️  Near-miss variants: {near_misses}")

    # Step 1: Registration check + heartbeat
    agents_map = check_agents_list()
    our_status = agents_map.get(AGENT, {}).get("status", "unregistered")
    need_reg = (isinstance(uptime, (int, float)) and uptime < 3600) or \
               our_status in ("offline", "stale", "unregistered", None)
    if need_reg:
        print(f"  Re-registering ({our_status})")
        register()
        report["action"] = "re-registered"
    else:
        report["action"] = "heartbeat-only"
    hb = heartbeat()
    final_status = check_agents_list().get(AGENT, {}).get("status", "unknown")
    report["final_status"] = final_status
    print(f"  Post-hb: {final_status}")

    # Step 2: Poll
    pr = poll_messages()
    msgs = []
    if "result" in pr:
        r = pr["result"]
        msgs = r if isinstance(r, list) else r.get("messages", []) if isinstance(r, dict) else []
    meaningful = [m for m in msgs if m.get("payload", {}).get("message") or m.get("payload", {}).get("text_content")]
    report["messages_found"] = len(meaningful)
    print(f"  Messages: {len(meaningful)} meaningful")
    write_inbox(meaningful)
    if meaningful:
        ack_all()

    # Step 3: Pipeline SQL
    print("\n  -- Pipeline SQL --")
    pl = run_pipeline_sql()
    print(f"  Pipeline: {pl.get('pipeline_total','?')} | Scraper: {pl.get('scraper_total','?')} | Sent: {pl.get('sent_count','?')}")
    print(f"  Sources: {pl.get('source_diversity','?')} | Events in DB: {pl.get('events_in_db','?')}")
    enr = pl.get("enrichment_signal", {})
    if enr:
        print(f"  Enrichment (n={enr.get('_sample',0)}): {enr.get('_meaningful',0)} meaningful ({enr.get('_meaningful_pct','?')}%)")
    event_gap = pl.get("events_in_db", 0) == 0
    print(f"  Event gap: {'⚠️ YES' if event_gap else '✅ No'}")

    # Step 4: Send reports
    print("\n  -- Reports --")
    payload = {
        "type": "search_cycle_report",
        "agent": AGENT, "status": final_status,
        "messages_found": len(meaningful),
        "cycle_ts": cycle_ts,
        "pipeline": PIPELINE,
        "pipeline_total": pl.get("pipeline_total"),
        "scraper_total": pl.get("scraper_total"),
        "sent_count": pl.get("sent_count"),
        "source_diversity": pl.get("source_diversity"),
        "event_count": pl.get("events_in_db", 0),
        "event_gap": event_gap,
        "imminent_events": pl.get("upcoming_events", []),
        "enrichment_signal": pl.get("enrichment_signal", {}),
        "fleet": report["fleet"],
        "hub_stats": report["hub_stats"],
    }
    for orch in valid_orchs:
        sr = send_message(orch, payload)
        sent = sr.get("result", {}).get("sent", False)
        print(f"  -> {orch}: {'✅' if sent else '❌'}")
        report[f"report_{orch}"] = sent
    for o in set(ORCHESTRATORS + FALLBACK_ORCHESTRATORS) - set(valid_orchs):
        print(f"  -> {o}: skipped (off-hub)")
        report[f"report_{o}"] = "skipped"

    # Summary
    summary = (f"CHICAGO CYCLE|pipe={pl.get('pipeline_total','?')}|"
               f"scraper={pl.get('scraper_total','?')}|sent={pl.get('sent_count','?')}|"
               f"ev_db={pl.get('events_in_db',0)}|gap={event_gap}|"
               f"msgs={len(meaningful)}|fleet={len(active)}/{len(known)}|"
               f"pending={pending}|uptime={uptime}s")
    print(f"\n  SUMMARY: {summary}")
    with open(f"/tmp/oliabo-chicago-cycle-{int(cycle_ts)}.json", "w") as f:
        json.dump(report, f, indent=2, default=str)
    print("=== CYCLE COMPLETE ===")
    return report

if __name__ == "__main__":
    main()
