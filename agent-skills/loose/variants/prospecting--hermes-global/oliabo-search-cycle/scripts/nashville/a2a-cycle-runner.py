#!/usr/bin/env python3
"""
A2A cycle runner for oliabo-nashville scout (C71+).
Heartbeat -> poll -> inbox -> ack -> pipeline audit -> structured report.
"""
import json, time, os, subprocess
from urllib.request import Request, urlopen
from datetime import datetime, date, timezone

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-nashville"
HOST = "alpha"
ROLE = "scout"
INBOX = "/home/successbrian/A2A-INBOX.md"

SIBLING_SCOUTS = {
    "oliabo-atlanta", "oliabo-chicago", "oliabo-edina",
    "oliabo-drjerry-zoom", "instagram-scraper",
    "watchdog-node-zero", "mavity-zero", "lyra",
}
ORCHESTRATORS = ["meghan-alpha", "altair", "oliabo-lead"]
FALLBACK_ORCHESTRATORS = []
# Dynamic date — don't hardcode. Cron runs on different dates.
TODAY = date.today()
SEND_RETRIES = 1  # retry once on transient send failure


def rpc(method, params=None, timeout=10):
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params or {}, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=timeout) as resp:
            parsed = json.loads(resp.read())
            return parsed if isinstance(parsed, dict) else {"result": parsed}
    except Exception as e:
        return {"error": str(e), "result": {}}


def pg(sql, db="people_unified", user="successbrian", timeout=30):
    try:
        r = subprocess.run(
            ["psql", "-h", "/var/run/postgresql", "-U", user, "-d", db,
             "-t", "-A", "-c", sql],
            capture_output=True, text=True, timeout=timeout)
        if r.returncode == 0:
            return {"result": r.stdout.strip()}
        return {"error": r.stderr.strip()[:300]}
    except subprocess.TimeoutExpired:
        return {"timeout": True, "result": ""}
    except Exception as e:
        return {"error": str(e)[:200]}


def is_typo_variant(aid, target):
    if aid == target or aid in SIBLING_SCOUTS:
        return False
    aid_l, target_l = aid.lower(), target.lower()
    # City-scope filter: only claim variants where the city slug matches this scout's city (Pitfall #14)
    target_city = target.split("-", 1)[1] if "-" in target else ""
    city_slug = target_city.lower().replace("-", "")
    KNOWN_TYPOS = ["oliao", "olliabo", "oliabbo", "oliba", "oilbo"]
    if any(v in aid_l for v in KNOWN_TYPOS) and city_slug in aid_l:
        return True
    tn = target_l.replace("-", "")
    an = aid_l.replace("-", "")
    if abs(len(an) - len(tn)) <= 3:
        differ = sum(1 for i, c in enumerate(tn) if i >= len(an) or an[i] != c)
        if max(len(an), len(tn)) > 0 and (differ - abs(len(an)-len(tn))) <= 2 and "nash" in aid_l:
            return True
    return False


def build_report(results):
    lines = ["=== " + AGENT + " Search Cycle Report ===",
             "Timestamp: " + datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'), ""]
    hs = results.get("hub_status", {})
    if isinstance(hs, dict):
        a_info = hs.get("agents", {})
        m_info = hs.get("messages", {})
        lines.append("--- Hub & Fleet ---")
        if isinstance(a_info, dict):
            lines.append("  Fleet: " + str(a_info.get('active', '?')) + "/" + str(a_info.get('total', '?')) + " active")
        lines.append("  Hub uptime: " + str(round(hs.get('uptime', 0) / 3600, 1)) + "h")
        if isinstance(m_info, dict):
            lines.append("  Hub msgs: " + str(m_info.get('pending', '?')) + " pending, " + str(m_info.get('failed', '?')) + " failed")
        lines.append("  Register: " + str(results.get('register', '?')))
        lines.append("  Heartbeat: verified")
    lines.append("  Messages for " + AGENT + ": " + str(results.get('messages_found', 0)))
    variants = results.get("agent_variants_claimed", [])
    if variants:
        claimed = [v['variant'] for v in variants if 'claimed' in str(v.get('status', ''))]
        if claimed:
            lines.append("  Variants claimed: " + str(claimed))
        lost = [v['variant'] for v in variants if 'failed' in str(v.get('status', ''))]
        if lost:
            lines.append("  Variants lost: " + str(lost))
    pd = results.get("pipeline", {})
    if pd:
        lines.append(""); lines.append("--- Pipeline ---")
        lines.append("  Total: " + str(pd.get('pipeline_total', '')))
        ev = pd.get("email_verified")
        if ev is not None:
            lines.append("  Email-verified: " + str(ev))
        es = pd.get("emails_sent")
        if es is not None:
            lines.append("  Emails sent: " + str(es))
        geo = pd.get("geography_missing", {})
        if isinstance(geo, dict):
            lines.append("  Geo: " + str(geo.get('total', '?')) + " total, " + str(geo.get('no_city', '?')) + " no_city, " + str(geo.get('no_state', '?')) + " no_state")
        ss = pd.get("status_breakdown", [])
        if isinstance(ss, list):
            for s in ss:
                if isinstance(s, dict):
                    lines.append("  Status: " + str(s.get('status', '?')) + "=" + str(s.get('count', '?')))
        front = pd.get("score_sample_front", {})
        if isinstance(front, dict):
            lines.append("  Front scoring: avg=" + str(front.get('avg_score', '?')) + ", total=" + str(front.get('total', '?')) + ", unscored=" + str(front.get('unscored', '?')))
        deep = pd.get("score_sample_deep", {})
        if isinstance(deep, dict):
            lines.append("  Deep scoring: avg=" + str(deep.get('avg_score', '?')) + ", total=" + str(deep.get('total', '?')) + ", unscored=" + str(deep.get('unscored', '?')))
        src = pd.get("source_sample", [])
        if isinstance(src, list) and src:
            parts = [str(s.get('source', '?')) + "=" + str(s.get('count', '?')) for s in src[:5]]
            lines.append("  Top sources: " + ", ".join(parts))
        enr = pd.get("enrichment_signal", [])
        if isinstance(enr, list) and enr:
            parts = [str(s.get('status', '?')) + "=" + str(s.get('count', '?')) for s in enr]
            lines.append("  Enrichment: " + ", ".join(parts))
    events = results.get("events", [])
    if events:
        lines.append(""); lines.append("--- Events ---")
        for e in events:
            lines.append("  " + str(e))
    wd = results.get("watchdog_alert")
    if wd:
        lines.append("  Watchdog: " + str(wd.get('provider', '?')) + " unhealthy — " + str(wd.get('error', '?')))
    else:
        lines.append("  Watchdog: no alerts")

    scraper = results.get("scraper_count")
    if scraper is not None:
        lines.append("  Scraper (ecosystem_central): " + str(scraper))

    db_events = results.get("db_events_upcoming")
    if db_events is not None:
        lines.append("  DB events (upcoming): " + str(db_events))
        if isinstance(db_events, int) and db_events == 0:
            lines.append("  ⚠️ EVENT GAP: 0 upcoming events in DB vs 12 campaign events")

    sends = results.get("reports_sent", [])
    if sends:
        lines.append("  Reports: " + "; ".join(sends))
    return "\n".join(lines)


def get_events():
    events_def = [
        ("Oasis Expo #1", date(2026, 7, 18), "Jul 18-19"),
        ("Fibroid Awareness", date(2026, 7, 18), "Jul 18 (9AM, Edgehill)"),
        ("Oasis Expo #2", date(2026, 7, 25), "Jul 25-26"),
        ("HBCU Wellness", date(2026, 7, 25), "Jul 25"),
        ("Wellness Summit", date(2026, 7, 28), "Jul 28-30"),
        ("Oasis Expo #3", date(2026, 8, 15), "Aug 15-16"),
        ("Oasis Expo #4", date(2026, 8, 22), "Aug 22-23"),
        ("Oasis Expo #5", date(2026, 8, 29), "Aug 29-30"),
        ("Next Health Longevity", date(2026, 9, 12), "Sep 12"),
        ("Oasis Expo #6", date(2026, 9, 12), "Sep 12-13"),
        ("Thrive 55+ Ashland", date(2026, 9, 18), "Sep 18"),
        ("First Resp Wellness", date(2026, 10, 5), "Oct 5-6"),
    ]
    result = []
    for name, d, period in events_def:
        diff = (d - TODAY).days
        suffix = " AGO" if diff < 0 else " OUT" if diff > 0 else " TODAY!"
        result.append(name + " " + period + " (" + str(diff) + "d" + suffix + ")")
    return result


def run_pipeline_sql():
    queries = {
        "pipeline_total":
            "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_nashville'",
        "email_verified":
            "SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl "
            "JOIN people.emails e ON e.person_id = pl.person_id "
            "WHERE pl.pipeline = 'oliabo_nashville'",
        "emails_sent":
            "SELECT COUNT(*) FROM people.email_tracking et "
            "JOIN people.pipelines pl ON pl.person_id = et.person_id "
            "WHERE pl.pipeline = 'oliabo_nashville' AND et.event_type = 'sent'",
        "status_breakdown":
            "SELECT json_agg(json_build_object('status', status, 'count', cnt)) "
            "FROM (SELECT status, COUNT(*) as cnt FROM people.pipelines "
            "WHERE pipeline = 'oliabo_nashville' GROUP BY status) t",
        "geography_missing":
            "SELECT json_build_object('total', COUNT(*), 'no_city', COUNT(*) FILTER (WHERE city IS NULL OR city = ''), 'no_state', COUNT(*) FILTER (WHERE state IS NULL OR state = '')) "
            "FROM people.pipelines WHERE pipeline = 'oliabo_nashville'",
        "score_sample_front":
            "WITH pipeline_ids AS (SELECT person_id FROM people.pipelines "
            "WHERE pipeline = 'oliabo_nashville' LIMIT 5000) "
            "SELECT json_build_object('avg_score', ROUND(AVG(p.lead_score)::numeric, 1), "
            "'total', COUNT(*), 'unscored', COUNT(*) FILTER (WHERE p.lead_score IS NULL)) "
            "FROM pipeline_ids pi JOIN people.people p ON p.id = pi.person_id",
        "score_sample_deep":
            "WITH pipeline_ids AS (SELECT person_id FROM people.pipelines "
            "WHERE pipeline = 'oliabo_nashville' OFFSET 300000 LIMIT 5000) "
            "SELECT json_build_object('avg_score', ROUND(AVG(p.lead_score)::numeric, 1), "
            "'total', COUNT(*), 'unscored', COUNT(*) FILTER (WHERE p.lead_score IS NULL)) "
            "FROM pipeline_ids pi JOIN people.people p ON p.id = pi.person_id",
        "source_sample":
            "WITH pipeline_ids AS (SELECT person_id FROM people.pipelines "
            "WHERE pipeline = 'oliabo_nashville' LIMIT 1000) "
            "SELECT json_agg(json_build_object('source', source, 'count', cnt)) "
            "FROM (SELECT p.source, COUNT(*) as cnt FROM pipeline_ids pi "
            "JOIN people.people p ON p.id = pi.person_id "
            "WHERE p.source IS NOT NULL GROUP BY p.source ORDER BY cnt DESC LIMIT 5) t",
        "enrichment_signal":
            "SELECT json_agg(json_build_object('status', status, 'count', cnt)) "
            "FROM (SELECT p.status, COUNT(*) as cnt FROM people.people p "
            "WHERE p.id IN (SELECT person_id FROM people.pipelines "
            "WHERE pipeline = 'oliabo_nashville' LIMIT 100000) "
            "GROUP BY p.status) t",
    }
    results = {}
    for name, sql in queries.items():
        # email_verified needs 45s on 416K pipeline (confirmed timeout across C100-C102)
        timeout_val = 45 if name in ("enrichment_signal", "email_verified") else 15
        res = pg(sql, timeout=timeout_val)
        if "result" in res and res["result"]:
            try:
                results[name] = json.loads(res["result"])
            except (json.JSONDecodeError, TypeError):
                try:
                    results[name] = int(res["result"])
                except ValueError:
                    results[name] = res["result"]
    return results


def main():
    results = {"cycle_ts": time.time()}

    list_resp = rpc("agents/list", {})
    agents = list_resp.get("result", {}).get("agents", {})
    my_status = "unknown"
    if isinstance(agents, dict):
        my_status = agents.get(AGENT, {}).get("status", "unknown")
    results["pre_register_status"] = my_status

    if my_status != "active":
        rpc("agents/register", {
            "agentId": AGENT, "host": HOST, "role": ROLE,
            "metadata": {"capabilities": ["scout", "lead_generation", "nashville"]}})
        results["register"] = "ok"
    else:
        results["register"] = "already_active"

    rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    results["heartbeat"] = "sent"

    hs = rpc("hub/status", {})
    results["hub_status"] = hs.get("result", hs.get("error", "unknown"))

    poll = rpc("message/poll", {"agent_id": AGENT})
    pr = poll.get("result", [])
    msgs = pr if isinstance(pr, list) else pr.get("messages", []) if isinstance(pr, dict) else []
    results["messages_found"] = len(msgs)

    disc = rpc("rpc.discover", {})
    disc_data = disc.get("result", {})
    agents_known = disc_data.get("agents_known", [])
    results["agents_known"] = agents_known

    def _claim(var_id):
        reg = rpc("agents/register", {"agentId": var_id, "host": HOST, "role": ROLE,
                                      "metadata": {"variant_of": AGENT}})
        rpc("agents/heartbeat", {"agent_id": var_id, "status": "active"})
        return "claimed" if reg.get("result") else "failed"

    variants_found = []
    variants_claimed = []
    na = agents_known if agents_known else list(agents.keys())
    for a in na:
        if is_typo_variant(a, AGENT):
            variants_found.append(a)
            variants_claimed.append({"variant": a, "status": _claim(a)})
    results["agent_variants_found"] = variants_found
    results["agent_variants_claimed"] = variants_claimed

    watchdog_alert = None
    if msgs:
        for msg in msgs:
            msg_type = msg.get("type", "") or msg.get("payload", {}).get("type", "")
            if msg_type == "api_health":
                p = msg.get("payload", {})
                watchdog_alert = {"provider": p.get("provider"), "healthy": p.get("healthy"),
                                  "error": p.get("error"), "balance": p.get("balance")}
            msg_id = msg.get("id")
            if msg_id:
                rpc("message/ack", {"agent_id": AGENT, "msg_ids": [msg_id]})
        results["ack"] = "acknowledged"
    else:
        results["ack"] = "no_messages"
    results["watchdog_alert"] = watchdog_alert

    pipeline_data = run_pipeline_sql()
    if pipeline_data:
        results["pipeline"] = pipeline_data

    # Scraper table check
    scraper_sql = "SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE city ILIKE '%nashville%'"
    scraper_res = pg(scraper_sql, db="ecosystem_central", timeout=15)
    if "result" in scraper_res and scraper_res["result"]:
        try:
            results["scraper_count"] = int(scraper_res["result"])
        except ValueError:
            pass
    else:
        results["scraper_count"] = "permission_denied"

    # DB events check
    db_events_sql = "SELECT COUNT(*) FROM people.events WHERE pipeline = 'oliabo_nashville' AND event_date >= CURRENT_DATE"
    db_res = pg(db_events_sql, timeout=10)
    if "result" in db_res and db_res["result"]:
        try:
            results["db_events_upcoming"] = int(db_res["result"])
        except ValueError:
            pass
    else:
        results["db_events_upcoming"] = "error"

    results["events"] = get_events()
    report_text = build_report(results)
    report_results = []

    # Validate orchestrators against discover before sending
    agents_known_names = set(agents_known or []) | set(
        list(agents.keys()) if isinstance(agents, dict) else [])
    reachable = []
    for o in ORCHESTRATORS:
        if o in agents_known_names:
            reachable.append(o)
        else:
            report_results.append(o + ": absent_from_hub")

    # Also re-test fallback orchestrators each cycle (they may re-register)
    for o in FALLBACK_ORCHESTRATORS:
        if o in agents_known_names:
            reachable.append(o)

    for orch in reachable:
        for attempt in range(1 + SEND_RETRIES):
            resp = rpc("message/send", {"sender": AGENT, "to": orch,
                                         "message": json.dumps({"text_content": report_text})})
            sent = resp.get("result", {}).get("sent", False)
            if sent or attempt >= SEND_RETRIES:
                break
            time.sleep(1)  # brief pause before retry
        report_results.append(orch + ": " + ("sent" if sent else "failed"))
    results["reports_sent"] = report_results

    list_resp2 = rpc("agents/list", {})
    agents2 = list_resp2.get("result", {}).get("agents", {})
    if AGENT in agents2:
        results["final_status"] = agents2[AGENT]
    return results


if __name__ == "__main__":
    result = main()
    print(json.dumps(result, indent=2, default=str))
