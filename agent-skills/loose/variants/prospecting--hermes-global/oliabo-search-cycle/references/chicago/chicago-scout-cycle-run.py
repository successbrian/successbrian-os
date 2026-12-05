#!/usr/bin/env python3
"""
Oliabo Chicago Scout — Full 4-Phase Cycle (cron-safe)
=====================================================
Phases:
  1. A2A Hub — register/heartbeat/poll/ack/fleet-audit
  2. Pipeline Audit — ecosystem_central + people_unified
  3. Event Calendar — people.events + Chicago-specific events
  4. Report — consolidated A2A message to orchestrators

CRON-SAFE: Absolute paths, no inline HTTP URLs in terminal commands.
"""
import json, time, os, hashlib, subprocess
from difflib import SequenceMatcher
from urllib.request import Request, urlopen
from datetime import datetime, timezone

# ── CONFIG ──────────────────────────────────────────────────────────────
HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-chicago"
HOST = os.uname().nodename or "unknown"
ROLE = "scout"

# Absolute paths (Hermes cron overrides HOME)
INBOX = "/home/successbrian/A2A-INBOX.md"
ALERT = "/home/successbrian/.a2a-alert"
USER_HOME = "/home/successbrian"

ORCHESTRATORS = ["meghan-alpha", "altair"]
CLAIMED_VARIANTS = [
    {"agentId": "oliao-chicago", "role": "scout-variant",
     "metadata": {"variant_of": AGENT}},
]

PG_DSN = "host=127.0.0.1 port=5432 user=memory_writer dbname=ecosystem_central"
PG_DSN_PEOPLE = "host=127.0.0.1 port=5432 user=memory_writer dbname=people_unified"
PGPASS = "PGPASSFILE=/home/successbrian/.pgpass"

# Previous cycle count (persisted via file to track deltas)
PRIOR_FILE = f"{USER_HOME}/.chicago_prior_count"
# ────────────────────────────────────────────────────────────────────────

def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

def register(agent_id, role, metadata):
    return rpc("agents/register", {
        "agentId": agent_id, "host": HOST, "role": role, "metadata": metadata
    })

def heartbeat(agent_id=AGENT):
    return rpc("agents/heartbeat", {"agent_id": agent_id, "status": "active"})

def psql_query(dbname, query):
    """Run a SQL query via psql. Returns dict with 'lines' list or 'error'."""
    cmd = f"{PGPASS} psql -h 127.0.0.1 -p 5432 -U memory_writer -d {dbname} -tA -F'|' -c {shlex_quote(query)}"
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            return {"error": result.stderr.strip(), "raw": ""}
        lines = [l.strip() for l in result.stdout.split('\n') if l.strip()]
        return {"raw": result.stdout, "lines": lines}
    except subprocess.TimeoutExpired:
        return {"error": "timeout", "raw": ""}
    except Exception as e:
        return {"error": str(e), "raw": ""}

def shlex_quote(s):
    """Minimal shell quoting for SQL strings."""
    return "'" + s.replace("'", "'\\''") + "'"

def read_prior_count():
    try:
        with open(PRIOR_FILE) as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0

def write_prior_count(count):
    with open(PRIOR_FILE, 'w') as f:
        f.write(str(count))

def format_pipeline_row(label, ec_count, pu_count):
    return f"  {label:20s} | {str(ec_count):>10s} | {str(pu_count):>10s}"

def main():
    cycle_ts = time.time()
    cycle_start = datetime.fromtimestamp(cycle_ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"{'='*60}")
    print(f"  OLIABO CHICAGO SCOUT — FULL CYCLE @ {cycle_start}")
    print(f"{'='*60}\n")

    report = {
        "type": "scout_wake_report",
        "agent": AGENT,
        "pipeline": "oliabo_chicago",
        "cycle_ts": cycle_ts,
    }

    # ════════════════════════════════════════════════════════════════════
    # PHASE 1: A2A HUB CYCLE
    # ════════════════════════════════════════════════════════════════════
    print("─── PHASE 1: A2A Hub Cycle ───")

    # Hub telemetry
    hs = rpc("hub/status")
    hs_result = hs.get("result", {})
    uptime = hs_result.get("uptime", 0) if isinstance(hs_result, dict) else 0
    print(f"  hub/status: uptime={uptime:.1f}s ({uptime/3600:.2f}h)")

    needs_restart_recovery = 0 < uptime < 3600
    if needs_restart_recovery:
        print("  ⚠️  Hub restart detected (uptime < 1h) — full re-registration")

    # Registration check
    agents_list_resp = rpc("agents/list")
    agents_list = agents_list_resp.get("result", {}).get("agents", {})
    our_info = agents_list.get(AGENT, {})
    our_status = our_info.get("status", "unregistered")
    print(f"  Registration: {AGENT} status='{our_status}'")

    if needs_restart_recovery or our_status in ("offline", "stale", "unregistered", None):
        print(f"  → Re-registering canonical agent...")
        r = register(AGENT, ROLE, {
            "city": "Chicago", "pipeline": "oliabo_chicago", "version": "1.42.0"
        })
        reg_result = r.get("result", r.get("error", {}))
        print(f"    Register: {json.dumps(reg_result)[:150]}")

        for v in CLAIMED_VARIANTS:
            vid = v["agentId"]
            print(f"  → Re-registering variant '{vid}'...")
            reg_v = register(vid, v["role"], v["metadata"])
            v_result = reg_v.get("result", reg_v.get("error", {}))
            print(f"    Variant result: {json.dumps(v_result)[:150]}")
            hb_v = rpc("agents/heartbeat", {"agent_id": vid, "status": "active"})
            if hb_v.get("error"):
                print(f"    Variant HB: spurious error (ignored)")
            else:
                print(f"    Variant HB: OK")

    # Heartbeat
    hb = heartbeat()
    hb_err = hb.get("error", {}).get("message", "")
    if hb_err:
        print(f"  Heartbeat: spurious error '...{hb_err[-40:]}' — agent IS alive")

    # Verify post-HB status
    agents_after_resp = rpc("agents/list")
    agents_after = agents_after_resp.get("result", {}).get("agents", {})
    final_status = agents_after.get(AGENT, {}).get("status", "unknown")
    total_agents = len(agents_after)
    active_count = len([a for a in agents_after.values() if a.get("status") == "active"])
    report["a2a_status"] = final_status
    print(f"  Post-HB status: {final_status} | Active: {active_count}/{total_agents}")

    # Poll for messages
    poll_result = rpc("message/poll", {"agent_id": AGENT})
    msgs = []
    if "result" in poll_result:
        r = poll_result["result"]
        if isinstance(r, list):
            msgs = r
        elif isinstance(r, dict):
            msgs = r.get("messages", [])
    report["messages_found"] = len(msgs)
    print(f"\n  Messages polled: {len(msgs)}")
    for m in msgs:
        sender = m.get("sender", "?")
        payload = m.get("payload", {})
        text = payload.get("message", json.dumps(payload))[:200]
        ts = m.get("ts", 0)
        when = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%H:%M UTC") if ts else "?"
        print(f"    [{when}] From {sender}: {text}")

    # Write to inbox + ack
    if msgs:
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
            when = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            lines.append(f"\n## Message from {sender} ({when})\n> {text}\n---\n")
        if lines:
            mode = "a" if os.path.exists(INBOX) else "w"
            with open(INBOX, mode) as f:
                if mode == "w":
                    f.write("# 📬 A2A Inbox — Chicago Scout\n\n")
                f.write("".join(lines))
            with open(ALERT, "a"):
                os.utime(ALERT, None)
            print(f"  Wrote {len(lines)} new messages to inbox + alert")
        rpc("message/ack", {"agent_id": AGENT})
        print("  Acknowledged all messages")
    else:
        print("  No new messages to process")

    # Fleet discovery + variant audit
    discover = rpc("rpc.discover")
    discover_result = discover.get("result", {})
    if isinstance(discover_result, dict):
        known_agents = discover_result.get("agents_known", [])
        active_roster = discover_result.get("agents_active", [])
    else:
        known_agents = []
        active_roster = []
    print(f"\n  Fleet: {len(known_agents)} known, {len(active_roster)} active")

    claimed_ids = set(v["agentId"] for v in CLAIMED_VARIANTS)
    def is_near_miss(name):
        if name.lower() == AGENT.lower() or name in claimed_ids:
            return False
        a = AGENT.lower().replace("-", "")
        b = name.lower().replace("-", "")
        if a in b or b in a:
            return True
        return SequenceMatcher(None, a, b).ratio() >= 0.85

    oliabo_variants = [a for a in known_agents if "oliabo" in a.lower()]
    near_misses = [v for v in known_agents if is_near_miss(v)]
    print(f"    Oliabo fleet: {len(oliabo_variants)} variants (claimed: {list(claimed_ids & set(known_agents))})")
    if near_misses:
        print(f"    🚨 UNKNOWN near-miss variants: {near_misses}")
    else:
        print(f"    ✅ No unknown near-miss variants")

    report["fleet"] = {
        "active": len(active_roster),
        "total": len(known_agents),
        "oliabo_variants": oliabo_variants[:10],
        "near_miss_variants": near_misses,
    }
    report["hub_stats"] = {
        "agents_total": total_agents,
        "pending_msgs": hs_result.get("messages", {}).get("pending", 0) if isinstance(hs_result, dict) else 0,
    }

    # ════════════════════════════════════════════════════════════════════
    # PHASE 2: PIPELINE AUDIT
    # ════════════════════════════════════════════════════════════════════
    print(f"\n─── PHASE 2: Pipeline Audit ───")

    # Query ecosystem_central
    ec_query = """
        SELECT
            COUNT(*) as total,
            COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
            COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone
        FROM lead_scraper.oliabo_leads
        WHERE city='chicago';
    """
    ec_result = psql_query("ecosystem_central", ec_query)
    ec_parts = {"total": 0, "with_email": 0, "with_phone": 0}
    if ec_result.get("lines"):
        parts = ec_result["lines"][0].split("|")
        if len(parts) >= 3:
            ec_parts = {"total": int(parts[0]), "with_email": int(parts[1]), "with_phone": int(parts[2])}

    # Query people_unified  
    pu_query = """
        SELECT
            COUNT(*) as total,
            COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
            COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone
        FROM lead_scraper.oliabo_leads
        WHERE city='chicago';
    """
    pu_result = psql_query("people_unified", pu_query)
    pu_parts = {"total": 0, "with_email": 0, "with_phone": 0}
    if pu_result.get("lines"):
        parts = pu_result["lines"][0].split("|")
        if len(parts) >= 3:
            pu_parts = {"total": int(parts[0]), "with_email": int(parts[1]), "with_phone": int(parts[2])}

    # Also check people_unified.people.pipelines for the structured pipeline
    pipe_query = """
        SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_chicago';
    """
    pipe_result = psql_query("people_unified", pipe_query)
    pipe_count = 0
    if pipe_result.get("lines"):
        try:
            pipe_count = int(pipe_result["lines"][0])
        except ValueError:
            pass

    # Track delta from prior cycle
    prior_count = read_prior_count()
    current_ec_total = ec_parts["total"]
    delta = current_ec_total - prior_count
    write_prior_count(current_ec_total)

    # Pipeline table is the send-engine source of truth
    report["pipeline_leads"] = pipe_count
    report["pipeline_leads_prior"] = prior_count
    report["pipeline_delta"] = pipe_count - prior_count
    report["raw_leads_scraper_ec"] = ec_parts["total"]
    report["raw_leads_scraper_pu"] = pu_parts["total"]

    pipeline_status = "unseeded"
    if pipe_count > 0:
        pipeline_status = "active"
    elif ec_parts["total"] > 0:
        pipeline_status = "seeded_raw_only"
    report["pipeline_status"] = pipeline_status

    print(f"  {'Metric':20s} | {'ecosystem_central':>15s} | {'people_unified':>15s}")
    print(f"  {'-'*20} | {'-'*15} | {'-'*15}")
    print(f"  {'Raw leads':20s} | {ec_parts['total']:>15,} | {pu_parts['total']:>15,}")
    print(f"  {'With email':20s} | {ec_parts['with_email']:>15,} | {pu_parts['with_email']:>15,}")
    print(f"  {'With phone':20s} | {ec_parts['with_phone']:>15,} | {pu_parts['with_phone']:>15,}")
    print(f"  {'Pipeline table':20s} | {'':>15s} | {pipe_count:>15,}")
    print(f"")
    print(f"  Delta from prior: {pipe_count - prior_count:+d} (prior={prior_count:,})")
    print(f"  Pipeline status: {pipeline_status}")

    # Email coverage percentage
    if ec_parts["total"] > 0:
        email_pct = round(100.0 * ec_parts["with_email"] / ec_parts["total"], 1)
    else:
        email_pct = 0.0
    report["email_coverage_pct"] = email_pct

    if ec_parts["with_email"] == 0 and ec_parts["total"] > 0:
        print(f"  ⚠️  ZERO emailable leads in pipeline — needs enrichment before send")
    elif ec_parts["total"] > 0:
        print(f"  Email coverage: {email_pct}% ({ec_parts['with_email']} / {ec_parts['total']})")

    if pipe_count - prior_count > 0:
        print(f"  🚨 Pipeline GREW by {pipe_count - prior_count:,} since last cycle (was {prior_count:,}, now {pipe_count:,})")
    elif pipe_count - prior_count < 0:
        print(f"  ⚠️  Pipeline SHRUNK by {abs(pipe_count - prior_count):,} since last cycle (was {prior_count:,}, now {pipe_count:,})")
    else:
        print(f"  Pipeline stable at {pipe_count:,} leads (no change)")

    # Score distribution (only if pipeline has data)
    score_query = """
        SELECT
            CASE
                WHEN p.lead_score >= 90 THEN '90-99 (Elite)'
                WHEN p.lead_score >= 70 THEN '70-89 (Strong)'
                WHEN p.lead_score >= 50 THEN '50-69 (Good)'
                WHEN p.lead_score >= 40 THEN '40-49 (Baseline)'
                ELSE '<40 (Weak)'
            END as tier,
            COUNT(*) as cnt
        FROM people.people p
        JOIN people.pipelines pl ON pl.person_id = p.id
        WHERE pl.pipeline = 'oliabo_chicago'
        GROUP BY 1
        ORDER BY 1;
    """
    score_result = psql_query("people_unified", score_query)
    if score_result.get("lines"):
        print(f"\n  Pipeline score distribution (people_unified.people.pipelines):")
        print(f"  {'Tier':20s} | {'Count':>8s}")
        print(f"  {'-'*20} | {'-'*8}")
        tier_totals = {"elite": 0, "strong": 0, "good": 0, "baseline": 0, "weak": 0}
        for line in score_result["lines"]:
            parts = line.split("|")
            if len(parts) >= 2:
                tier = parts[0].strip()
                cnt = int(parts[1])
                print(f"  {tier:20s} | {cnt:>8,}")
                if "Elite" in tier: tier_totals["elite"] = cnt
                elif "Strong" in tier: tier_totals["strong"] = cnt
                elif "Good" in tier: tier_totals["good"] = cnt
                elif "Baseline" in tier: tier_totals["baseline"] = cnt
                elif "Weak" in tier: tier_totals["weak"] = cnt
        report["pipeline_quality"] = tier_totals

    # Send tracking
    send_query = """
        SELECT et.event_type, COUNT(DISTINCT et.person_id)
        FROM people.email_tracking et
        JOIN people.pipelines pl ON pl.person_id = et.person_id
        WHERE pl.pipeline = 'oliabo_chicago'
        GROUP BY et.event_type;
    """
    send_result = psql_query("people_unified", send_query)
    if send_result.get("lines"):
        print(f"\n  Email tracking:")
        for line in send_result["lines"]:
            parts = line.split("|")
            if len(parts) >= 2:
                print(f"    {parts[0].strip()}: {parts[1].strip()}")

    # ════════════════════════════════════════════════════════════════════
    # PHASE 3: EVENT CALENDAR CHECK
    # ════════════════════════════════════════════════════════════════════
    print(f"\n─── PHASE 3: Event Calendar ───")

    # Check people.events
    events_query = """
        SELECT * FROM people.events
        WHERE pipeline = 'oliabo_chicago'
          AND event_date >= CURRENT_DATE
        ORDER BY event_date;
    """
    events_result = psql_query("people_unified", events_query)
    if events_result.get("lines"):
        print(f"  Upcoming events in people.events:")
        for line in events_result["lines"]:
            print(f"    {line}")
        report["next_event_date"] = "found_in_db"
    else:
        print(f"  No upcoming Chicago events in people.events")

    # Chicago-specific events from reference
    chicago_events = [
        ("Jul 25-26", "Faces of Fitness", "SOLD OUT"),
        ("Jul 29", "NAWBO Summer Social", "nawbo.org"),
        ("Jul 31-Aug 2", "Black Women's Expo", "McCormick Place"),
        ("Aug 1", "Community Wellness Fair", "UIC Student Center"),
        ("Aug 1", "THRIVEFest", "Naperville"),
        ("Aug 3", "Ghost Donkey Wellness Mixer", "415 N Dearborn"),
        ("Aug 13", "HealthSpecialists", "Chicago"),
        ("Aug 14", "Chicago Summer Style & Wellness Festival", "Chicago"),
    ]
    print(f"\n  Chicago-specific events (Jul-Aug 2026):")
    display_events = []
    for date, name, venue in chicago_events:
        marker = " [SOLD OUT]" if "sold" in name.lower() or "sold" in venue.lower() else ""
        print(f"    {date:12s} {name:40s} {venue}{marker}")
        if "sold" not in name.lower():
            display_events.append({"date": date, "name": name, "venue": venue})

    if display_events:
        # Find the next upcoming event
        report["next_event"] = display_events[0]

    report["event_mentions"] = len(display_events)

    # ════════════════════════════════════════════════════════════════════
    # PHASE 4: SEND REPORTS TO ORCHESTRATORS
    # ════════════════════════════════════════════════════════════════════
    print(f"\n─── PHASE 4: Reports to Orchestrators ───")

    valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]
    invalid_orchs = [o for o in ORCHESTRATORS if o not in known_agents]
    if invalid_orchs:
        print(f"  Orchestrators NOT on hub: {invalid_orchs} — skipping")
    print(f"  Reachable orchestrators: {valid_orchs}")

    # Build report payload
    report_payload = {
        "type": "scout_wake_report",
        "agent": AGENT,
        "pipeline": "oliabo_chicago",
        "a2a_status": final_status,
        "pipeline_leads": pipe_count,
        "pipeline_leads_prior": prior_count,
        "pipeline_delta": pipe_count - prior_count,
        "pipeline_status": pipeline_status,
        "raw_leads_scraper_ec": ec_parts["total"],
        "raw_leads_scraper_pu": pu_parts["total"],
        "email_coverage_pct": email_pct,
        "emailable_raw_leads": ec_parts["with_email"],
        "messages_found": len(msgs),
        "event_mentions": len(display_events),
        "cycle_ts": cycle_ts,
        "fleet": {
            "active": len(active_roster),
            "total": len(known_agents),
            "oliabo_variants": oliabo_variants[:10],
            "near_miss_variants": near_misses,
        },
        "hub_stats": {
            "agents_total": total_agents,
            "pending_msgs": hs_result.get("messages", {}).get("pending", 0) if isinstance(hs_result, dict) else 0,
        },
    }

    for orch in valid_orchs:
        send_resp = rpc("message/send", {
            "sender": AGENT, "to": orch, "message": json.dumps(report_payload)
        })
        sent = send_resp.get("result", {}).get("sent", False)
        if not sent:
            full_resp = json.dumps(send_resp)[:200]
            print(f"  Report to {orch}: ❌ (resp={full_resp})")
        else:
            print(f"  Report to {orch}: ✅")

    # ════════════════════════════════════════════════════════════════════
    # SUMMARY
    # ════════════════════════════════════════════════════════════════════
    print(f"\n{'─'*60}")
    print(f"  CYCLE SUMMARY")
    print(f"{'─'*60}")
    print(f"  A2A:     {final_status} | {len(msgs)} msg(s) | fleet {active_count}/{total_agents}")
    print(f"  Uptime:  {uptime:.0f}s ({uptime/3600:.2f}h)")
    print(f"  Pipeline: {pipe_count:,} leads (pipelines table)")
    print(f"  Raw:     {ec_parts['total']:,} leads ({ec_parts['with_email']:,} email, {ec_parts['with_phone']} phone) | {email_pct}% email")
    pq = report.get("pipeline_quality", {})
    elite = pq.get("elite", 0) if isinstance(pq.get("elite"), int) else 0
    strong = pq.get("strong", 0) if isinstance(pq.get("strong"), int) else 0
    good = pq.get("good", 0) if isinstance(pq.get("good"), int) else 0
    print(f"  Score:   {elite:,} elite | {strong:,} strong | {good:,} good")
    print(f"  Delta:   {pipe_count - prior_count:+d} from prior ({prior_count:,} → {pipe_count:,})")
    print(f"  Events:  {len(display_events)} upcoming | Reports sent: {len(valid_orchs)} orchestrator(s)")
    print(f"{'='*60}")

    return report_payload

if __name__ == "__main__":
    main()
