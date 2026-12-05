#!/usr/bin/env python3
"""
A2A Atlanta Full Scout Cycle — A2A hub ops + pipeline SQL queries + report.
Deployed as Hermes cron job — uses absolute paths, env= for psql.

Usage:
  python3 /path/to/a2a-atlanta-cycle-full.py

Customize AGENT, ORCHESTRATORS, and CLAIMED_VARIANTS for each scout.
"""
import json, time, os, hashlib, subprocess
from difflib import SequenceMatcher
from urllib.request import Request, urlopen

# ── SCOUT CONFIG ──────────────────────────────────────────────────────────────
HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-atlanta"
HOST = os.uname().nodename or "K11-ALPHA"
ROLE = "city-scout"
ORCHESTRATORS = ["meghan-alpha", "altair"]
CLAIMED_VARIANTS = []  # e.g., ["oliao-atlanta", "oliaboatlanta"]
PIPELINE_NAME = "oliabo_atlanta"
CAPABILITIES = ["lead-scouting", "event-discovery", "health-wellness-prospecting", "network-marketing", "atlanta-territory"]

# Absolute paths (Hermes cron overrides HOME; expanduser misresolves)
INBOX = "/home/successbrian/A2A-INBOX.md"
ALERT = "/home/successbrian/.a2a-alert"
# ──────────────────────────────────────────────────────────────────────────────

# ── JSON-RPC ──────────────────────────────────────────────────────────────────
def rpc(method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}


def send_message(sender, recipient, text_content):
    """Top-level 'message' param — avoids hub v3.0.0 HTTP 500 bug with multi-key payload dict."""
    return rpc("message/send", {"sender": sender, "to": recipient, "message": text_content})


# ── PSQL (list form + env= param — avoids shell pipe `|` interpretation) ─────
def psql_query(dbname, sql, timeout=30):
    """Run a SQL query against the specified database. Returns stdout string or None on failure."""
    env = os.environ.copy()
    env["PGPASSFILE"] = "/home/successbrian/.pgpass"
    cmd = ["psql", "-h", "127.0.0.1", "-p", "5432", "-U", "memory_writer",
           "-d", dbname, "-tA", "-F|", "-c", sql]
    try:
        r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
        if r.returncode == 0:
            return r.stdout.strip()
        return f"ERROR: {r.stderr.strip()[:200]}"
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
    except Exception as e:
        return f"EXCEPTION: {e}"


# ── INBOX ─────────────────────────────────────────────────────────────────────
def write_inbox(msgs):
    """Append new meaningful messages to markdown inbox + touch alert flag. Dedup by MD5."""
    if not msgs:
        return

    def _meaningful(m):
        payload = m.get("payload", {})
        return bool(payload.get("message") or payload.get("text_content"))
    msgs = [m for m in msgs if _meaningful(m)]
    if not msgs:
        return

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


# ── PIPELINE SQL ──────────────────────────────────────────────────────────────
def run_pipeline_queries():
    """Collect pipeline stats for the cycle report."""
    queries = {
        "pipeline_count": (
            "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta'"
        ),
        "scraper_count": (
            "SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE city ILIKE 'atlanta'"
        ),
        "score_distribution": (
            "SELECT CASE WHEN p.lead_score >= 90 THEN '90-99 (Elite)'"
            "     WHEN p.lead_score >= 70 THEN '70-89 (Strong)'"
            "     WHEN p.lead_score >= 50 THEN '50-69 (Good)'"
            "     WHEN p.lead_score >= 40 THEN '40-49 (Baseline)'"
            "     ELSE '<40 (Weak)' END as tier,"
            "  COUNT(*) as cnt"
            "  FROM people.people p"
            "  JOIN people.pipelines pl ON pl.person_id = p.id"
            "  WHERE pl.pipeline = 'oliabo_atlanta'"
            "  GROUP BY 1 ORDER BY 1"
        ),
        "email_count": (
            "SELECT COUNT(DISTINCT e.person_id)"
            "  FROM people.pipelines pl"
            "  JOIN people.emails e ON e.person_id = pl.person_id"
            "  WHERE pl.pipeline = 'oliabo_atlanta'"
        ),
        "enrichment_distribution": (
            "SELECT p.status, COUNT(*) as cnt"
            "  FROM people.people p"
            "  JOIN people.pipelines pl ON pl.person_id = p.id"
            "  WHERE pl.pipeline = 'oliabo_atlanta'"
            "  GROUP BY p.status ORDER BY cnt DESC"
        ),
        "city_normalize": (
            "UPDATE lead_scraper.oliabo_leads SET city='Atlanta'"
            "  WHERE city ILIKE 'atlanta%' AND city != 'Atlanta'"
        ),
    }
    results = {}
    for name, sql in queries.items():
        if name == "city_normalize":
            results[name] = psql_query("ecosystem_central", sql)
        elif name == "scraper_count":
            results[name] = psql_query("ecosystem_central", sql)
        else:
            results[name] = psql_query("people_unified", sql, timeout=45)
    return results


def format_report(sql_results, fleet, hub_data):
    """Format pipeline stats into human-readable report."""
    pipeline = sql_results.get("pipeline_count", "N/A")
    scraper = sql_results.get("scraper_count", "N/A")
    emails = sql_results.get("email_count", "N/A")
    score_raw = sql_results.get("score_distribution", "")

    ts = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    parts = [
        f"=== Oliabo Atlanta Search Cycle Report ===",
        f"Timestamp: {ts}",
        f"Agent: {AGENT} (status: active)",
        "",
        "=== Pipeline Inventory ===",
        f"Pipeline contacts: {pipeline}",
        f"Scraper leads: {scraper}",
        f"Email coverage: {emails} with emails",
        "",
        "=== Lead Score Distribution ===",
    ]
    if score_raw and score_raw != "TIMEOUT" and not score_raw.startswith("ERROR"):
        for line in score_raw.split("\n"):
            if "|" in line:
                tier, cnt = line.split("|", 1)
                parts.append(f"{tier}: {cnt}")
    else:
        parts.append("(query failed or timed out)")

    parts.extend([
        "",
        "=== Enrichment Progress (people.people.status) ===",
    ])
    enrich_raw = sql_results.get("enrichment_distribution", "")
    if enrich_raw and enrich_raw != "TIMEOUT" and not enrich_raw.startswith("ERROR"):
        for line in enrich_raw.split("\n"):
            if "|" in line:
                status, cnt = line.split("|", 1)
                parts.append(f"  {status}: {cnt}")
    else:
        parts.append("  (query failed or timed out)")

    parts.extend([
        "",
        "=== Fleet Health ====",
        f"Active agents: {fleet['active']}/{fleet['total']}",
        f"Pending hub messages: {hub_data.get('pending_msgs', '?')}",
        f"Near-miss variants: {len(fleet.get('near_miss_variants', []))}",
        "",
        "=== Pipeline Status ===",
        f"Pipeline: {PIPELINE_NAME}",
        "Status: active (post-June 27 event standby)",
        "Next action: Awaiting orchestrator directive",
    ])
    return "\n".join(parts)


def variant_audit(known_agents, claimed_variants):
    """Detect typo variants using SequenceMatcher fuzzy ratio >= 0.85."""
    base = AGENT.replace("-", "").lower()
    near_misses = []
    for agent_name in known_agents:
        cleaned = agent_name.replace("-", "").lower()
        ratio = SequenceMatcher(None, base, cleaned).ratio()
        if ratio >= 0.85 and agent_name != AGENT and agent_name not in claimed_variants:
            near_misses.append((agent_name, round(ratio, 3)))
    return near_misses


# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    cycle_ts = time.time()
    cycle_start = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(cycle_ts))
    print(f"=== A2A Full Scout Cycle: {AGENT} @ {cycle_start} ===\n")

    # 1. rpc.discover (fleet roster)
    discover = rpc("rpc.discover")
    dr = discover.get("result", {})
    known_agents = dr.get("agents_known", []) if isinstance(dr, dict) else []
    active_agents = dr.get("agents_active", []) if isinstance(dr, dict) else []
    print(f"[1] rpc.discover: known={len(known_agents)}, active={len(active_agents)}")

    # 2. hub/status (uptime only)
    hs = rpc("hub/status")
    uptime = 0
    if isinstance(hs.get("result"), dict):
        uptime = hs["result"].get("uptime", 0)
    print(f"[2] hub/status: uptime={uptime:.0f}s")

    # 3. agents/list (detailed status)
    agents_list = rpc("agents/list")
    al = agents_list.get("result", {})
    if isinstance(al, dict) and "agents" in al:
        agents_map = al["agents"]
    else:
        agents_map = al if isinstance(al, dict) else {}
    our_info = agents_map.get(AGENT, {})
    our_status = our_info.get("status", "unregistered")
    print(f"[3] agents/list: our_status={our_status}")

    # 4. Register if needed
    action = "heartbeat-only"
    if our_status in ("offline", "stale", "unregistered", None) or (uptime and uptime < 3600):
        print("  ⚠ Re-registering...")
        rpc("agents/register", {"agentId": AGENT, "host": HOST, "role": ROLE,
                                "metadata": {"capabilities": CAPABILITIES}})
        action = "re-registered"

    # Re-register claimed variants EVERY cycle (outside the canonical guard)
    for variant in CLAIMED_VARIANTS:
        if variant not in known_agents:
            print(f"  ⚠ Missing claimed variant '{variant}' — re-registering...")
            rpc("agents/register", {"agentId": variant, "host": HOST, "role": ROLE + "-variant",
                                    "metadata": {"variant_of": AGENT}})

    # 5. Heartbeat
    hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    hb_err = hb.get("error", {}).get("message", "ok")
    print(f"[4] heartbeat: {hb_err}")
    for variant in CLAIMED_VARIANTS:
        rpc("agents/heartbeat", {"agent_id": variant, "status": "active"})

    # Verify post-hb
    verify = rpc("agents/list")
    vl = verify.get("result", {})
    if isinstance(vl, dict) and "agents" in vl:
        v_map = vl["agents"]
    else:
        v_map = vl if isinstance(vl, dict) else {}
    final_status = v_map.get(AGENT, {}).get("status", "unknown")
    print(f"  Verified: {final_status}")

    # 6. Poll
    poll = rpc("message/poll", {"agent_id": AGENT})
    pr = poll.get("result", [])
    if isinstance(pr, list):
        msgs = pr
    elif isinstance(pr, dict):
        msgs = pr.get("messages", [])
    else:
        msgs = []
    print(f"[5] poll: {len(msgs)} messages")

    # 7. Inbox + ack
    write_inbox(msgs)
    if msgs:
        rpc("message/ack", {"agent_id": AGENT})
        print("  Acked")

    # 8. Pipeline SQL
    print(f"[6] Running pipeline SQL...")
    sql_results = run_pipeline_queries()
    for name, val in sql_results.items():
        if name == "city_normalize":
            continue
        print(f"  {name}: {str(val)[:80]}")

    # 9. Variant audit
    near_misses = variant_audit(known_agents, CLAIMED_VARIANTS)
    if near_misses:
        print(f"[7] ⚠ Near-miss variants: {near_misses}")

    # 10. Validate orchestrators
    valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]
    skip_orchs = [o for o in ORCHESTRATORS if o not in known_agents]
    print(f"[8] Valid orchestrators: {valid_orchs}, skipped: {skip_orchs}")

    # 11. Build and send report
    fleet = {"active": len(active_agents), "total": len(known_agents),
             "near_miss_variants": [n[0] for n in near_misses]}
    hub_data = {"uptime": uptime, "pending_msgs": "?"}
    report = format_report(sql_results, fleet, hub_data)

    for orch in valid_orchs:
        res = send_message(AGENT, orch, report)
        sent = res.get("result", {}).get("sent", False)
        print(f"  Report to {orch}: {'✅' if sent else '❌'}")

    for orch in skip_orchs:
        # Also try skipped orchestrators (hub may accept for unregistered IDs)
        res = send_message(AGENT, orch, report)
        sent = res.get("result", {}).get("sent", False)
        print(f"  Report to {orch} (skip): {'✅' if sent else '❌'}")

    # 12. Summary
    elapsed = time.time() - cycle_ts
    summary = json.dumps({
        "agent": AGENT, "status": final_status, "action": action,
        "messages_found": len(msgs), "orchs_valid": valid_orchs,
        "orchs_skipped": skip_orchs, "near_misses": len(near_misses),
        "fleet_active": len(active_agents), "fleet_total": len(known_agents),
        "pipeline": sql_results.get("pipeline_count", "?"),
        "scraper": sql_results.get("scraper_count", "?"),
        "enrichment": "(included in report text)",
        "uptime_s": round(uptime), "elapsed_s": round(elapsed, 1),
    })
    print(f"\n=== SUMMARY ===\n{summary}")


if __name__ == "__main__":
    main()
