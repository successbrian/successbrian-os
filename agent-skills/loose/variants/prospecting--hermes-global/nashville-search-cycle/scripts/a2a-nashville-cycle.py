#!/usr/bin/env python3
"""
A2A Nashville Scout Cycle — poll hub, process directives, audit pipeline, report.
Follows the canon scout-wake-cycle pattern (4 phases) for Hermes cron context.
Uses absolute paths for all files to avoid HOME misresolution under Hermes cron.

Usage:
  python3 scripts/a2a-nashville-cycle.py

Customize AGENT and ORCHESTRATORS for each scout agent. Idempotent — safe on cron.
"""
import json
import time
import hashlib
import os
import sys
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-nashville"
AGENT_HOST = "k11-alpha"
AGENT_ROLE = "city-scout"

# Absolute paths — Path.home() and expanduser("~") misresolve under Hermes cron
INBOX = "/home/successbrian/A2A-INBOX.md"
ALERT = "/home/successbrian/.a2a-alert"
HOME = "/home/successbrian"
REACHABLE_LOG = os.path.join(HOME, ".a2a-reachable.json")

CYCLE_START = time.time()
CYCLE_TS = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(CYCLE_START))

ORCHESTRATORS = ["altair", "meghan-alpha", "oliabo-lead"]


def rpc(method, params=None):
    """Safe JSON-RPC call that always returns dict with 'result' key."""
    if params is None:
        params = {}
    body = json.dumps({"jsonrpc": "2.0", "method": method,
                       "params": params, "id": 1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())
    except (URLError, HTTPError, OSError, json.JSONDecodeError) as e:
        return {"error": str(e), "result": {}}


def is_agent_active(agent_id):
    """Check if agent is registered and active on the hub."""
    result = rpc("agents/list")
    agents = result.get("result", {}).get("agents", {})
    if isinstance(agents, dict):
        info = agents.get(agent_id)
        if info and isinstance(info, dict):
            return info.get("status") in ("active", "online")
    return False


def register_agent():
    """Register the agent on the hub."""
    return rpc("agents/register", {
        "agentId": AGENT, "host": AGENT_HOST, "role": AGENT_ROLE,
        "metadata": {
            "pipeline": "oliabo_nashville", "city": "Nashville", "state": "TN",
            "capabilities": ["prospecting", "search", "city-scout"]
        }
    })


def heartbeat():
    """Send heartbeat with status=active."""
    return rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})


def poll_messages():
    """Poll hub for pending messages."""
    return rpc("message/poll", {"agent_id": AGENT})


def ack_messages():
    """Acknowledge all pending messages."""
    return rpc("message/ack", {"agent_id": AGENT})


def meaningful(m):
    """Filter out empty-payload broadcast messages."""
    payload = m.get("payload", {})
    return bool(payload.get("message") or payload.get("text_content") or payload.get("data"))


def write_to_inbox(msgs):
    """Write new messages to markdown inbox with content-hash dedup."""
    if not msgs:
        return 0
    existing_content = ""
    if os.path.exists(INBOX):
        with open(INBOX, "r") as f:
            existing_content = f.read()

    lines = []
    for m in msgs:
        if not meaningful(m):
            continue
        sender = m.get("sender", m.get("from_agent", "unknown"))
        payload = m.get("payload", {})
        text = payload.get("message") or payload.get("text_content") or json.dumps(payload)
        ts = m.get("ts", m.get("created_at", time.time()))
        digest = hashlib.md5(json.dumps(m, sort_keys=True).encode()).hexdigest()[:8]
        if digest in existing_content:
            continue
        when = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(ts))
        lines.append(f"\n## Message from {sender} ({when})\n> {text}\n---\n")

    if lines:
        with open(INBOX, "a") as f:
            if not os.path.exists(INBOX):
                f.write("# 📬 A2A Inbox\n\n")
            f.write("".join(lines))
        open(ALERT, "a").close()
    return len(lines)


def load_reachable():
    """Load cached orchestrator reachability state."""
    if os.path.exists(REACHABLE_LOG):
        try:
            with open(REACHABLE_LOG) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def save_reachable(state):
    """Save orchestrator reachability state."""
    state["_updated_ts"] = CYCLE_TS
    with open(REACHABLE_LOG, "w") as f:
        json.dump(state, f, indent=2)


def send_report(reachable_state, status, msg_count, pipeline_info, event_info):
    """Send search cycle report to reachable orchestrators via single-key text_content payload."""
    report_data = {
        "type": "search_cycle_report", "agent": AGENT, "status": status,
        "messages_found": msg_count, "cycle_ts": CYCLE_START,
        "pipeline": "oliabo_nashville",
        "pipeline_status": pipeline_info.get("status", "unknown"),
        "pipeline_leads": pipeline_info.get("lead_count", 0),
        "event_info": event_info, "cycle_time_utc": CYCLE_TS,
    }
    text_content = json.dumps(report_data)

    results = {}
    for orch in ORCHESTRATORS:
        cached = reachable_state.get(orch, {"consecutive_fails": 0, "confirmed_unregistered": False})
        if cached.get("confirmed_unregistered") or cached.get("consecutive_fails", 0) >= 3:
            results[orch] = {"skipped": True, "reason": "pruned_after_3_fails"}
            continue

        result = rpc("message/send", {
            "from": AGENT, "to": orch, "payload": {"text_content": text_content}
        })
        sent = result.get("result", {}).get("sent", False)
        msg_id = result.get("result", {}).get("message_id", "")
        if sent and msg_id:
            results[orch] = {"sent": True, "message_id": msg_id}
            cached["consecutive_fails"] = 0
            cached["confirmed_unregistered"] = False
        else:
            results[orch] = {"sent": False, "raw": str(result)[:200]}
            cached["consecutive_fails"] += 1
            if cached["consecutive_fails"] >= 3:
                cached["confirmed_unregistered"] = True
        reachable_state[orch] = cached

    save_reachable(reachable_state)
    return results


def _write_agent_report(summary_text):
    """Write cycle report to lead_scraper.agent_reports in ecosystem_central as primary delivery."""
    import subprocess
    safe = summary_text.replace("'", "''")
    sql = f"INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary) VALUES ('{AGENT}', 'cycle_report', '{safe}');"
    try:
        env = os.environ.copy()
        env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
        r = subprocess.run(
            ['psql', '-h', '127.0.0.1', '-U', 'memory_writer', '-d', 'ecosystem_central', '-c', sql],
            capture_output=True, text=True, timeout=15, env=env
        )
        return r.stdout.strip() if r.returncode == 0 else f"error: {r.stderr[:200]}"
    except Exception as e:
        return f"error: {str(e)}"


def main():
    # === PHASE 0: Hub discovery + name variant audit ===
    try:
        disc = rpc("rpc.discover")
        d = disc.get("result", {})
        if isinstance(d, dict):
            agents_known = d.get("agents_known", [])
            agents_active = d.get("agents_active", [])
        else:
            agents_known, agents_active = [], []
    except Exception:
        agents_known, agents_active = [], []

    known_count = len(agents_known) if isinstance(agents_known, list) else 0
    active_count = len(agents_active) if isinstance(agents_active, list) else 0

    # Name variant audit
    from difflib import SequenceMatcher
    variant_found = False
    for name in (agents_known if isinstance(agents_known, list) else []):
        if name == AGENT:
            continue
        ratio = SequenceMatcher(None, AGENT.replace("-", ""), name.replace("-", "")).ratio()
        if 0.85 <= ratio < 1.0:
            variant_found = True

    # === PHASE 1: Register/Heartbeat ===
    reg_needed = False
    if not is_agent_active(AGENT):
        register_agent()
        heartbeat()
        if not is_agent_active(AGENT):
            heartbeat()
        reg_needed = True
    else:
        hb_result = heartbeat()

    # === PHASE 2: Poll Messages ===
    poll_result = poll_messages()
    r = poll_result.get("result", poll_result)
    if isinstance(r, list):
        msgs = r
    elif isinstance(r, dict):
        msgs = r.get("messages", [])
    else:
        msgs = []
    msg_count = len(msgs)
    inbox_count = write_to_inbox(msgs)
    if msgs:
        ack_messages()

    # === PHASE 3: Pipeline Audit ===
    pipeline_info = {"pipeline": "oliabo_nashville", "lead_count": "N/A",
                     "status": "unknown", "email_count": "N/A"}
    try:
        import psycopg2
        conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_nashville'")
        pipeline_info["lead_count"] = cur.fetchone()[0]
        cur.execute("SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl JOIN people.emails e ON e.person_id = pl.person_id WHERE pl.pipeline = 'oliabo_nashville'")
        pipeline_info["email_count"] = cur.fetchone()[0]
        cur.execute("SELECT p.status, COUNT(*) as cnt FROM people.pipelines p WHERE p.pipeline = 'oliabo_nashville' GROUP BY p.status ORDER BY cnt DESC LIMIT 1")
        row = cur.fetchone()
        pipeline_info["status"] = row[0] if row else "empty"
        cur.execute("SELECT COUNT(*) FROM people.email_tracking et JOIN people.pipelines pl ON pl.person_id = et.person_id WHERE pl.pipeline = 'oliabo_nashville' AND et.event_type = 'sent'")
        pipeline_info["sent_count"] = cur.fetchone()[0]
        cur.close()
        conn.close()
    except ImportError:
        pipeline_info["db_error"] = "psycopg2 not available"
    except Exception as e:
        pipeline_info["db_error"] = str(e)

    # Scraper table audit
    pipeline_info["scraper_leads"] = "N/A"
    try:
        import psycopg2
        conn2 = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="ecosystem_central")
        cur2 = conn2.cursor()
        cur2.execute("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE city ILIKE '%nashville%'")
        pipeline_info["scraper_leads"] = cur2.fetchone()[0]
        cur2.close()
        conn2.close()
    except Exception:
        pipeline_info["scraper_leads"] = "error"

    # === PHASE 4: Event Calendar ===
    event_info = {}
    try:
        import psycopg2
        conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
        cur = conn.cursor()
        cur.execute("SELECT event_name, event_date, venue, event_type FROM people.events WHERE pipeline = 'oliabo_nashville' ORDER BY event_date ASC LIMIT 5")
        events = cur.fetchall()
        if events:
            ev = events[0]
            event_info = {
                "event_name": ev[0], "event_date": str(ev[1]) if ev[1] else "TBD",
                "venue": ev[2] or "TBD", "event_type": ev[3] or "TBD",
                "upcoming_count": len(events),
            }
        else:
            event_info = {"event_name": "None scheduled", "event_date": "N/A"}
        cur.close()
        conn.close()
    except Exception as e:
        event_info = {"error": str(e)}

    # === PHASE 5: Send Report ===
    reachable_state = load_reachable()
    send_results = send_report(reachable_state, "active", msg_count, pipeline_info, event_info)

    # Primary delivery: lead_scraper.agent_reports
    summary = (
        f"Pipeline:{pipeline_info.get('lead_count','N/A')} "
        f"Email:{pipeline_info.get('email_count','N/A')} "
        f"Sent:{pipeline_info.get('sent_count','N/A')} "
        f"Scraper:{pipeline_info.get('scraper_leads','N/A')} "
        f"Fleet:{active_count}/{known_count} "
        f"Msgs:{msg_count}"
    )
    _write_agent_report(summary)

    # === OUTPUT ===
    lines = [
        f"# Oliabo Nashville Scout - A2A Search Cycle Report",
        f"Cycle Time: {CYCLE_TS}",
        f"Hub Fleet: {active_count} active / {known_count} known",
        f"Heartbeat: {'OK (re-registered)' if reg_needed else 'OK'}",
        f"",
        f"Messages Polled: {msg_count}",
        f"Inbox Writes: {inbox_count}",
        f"",
        f"--- Pipeline Audit ---",
        f"Pipeline Table: {pipeline_info.get('lead_count', 'N/A')} leads",
        f"Email-verified: {pipeline_info.get('email_count', 'N/A')}",
        f"Sent: {pipeline_info.get('sent_count', 'N/A')}",
        f"Status: {pipeline_info.get('status', 'N/A')}",
        f"Scraper: {pipeline_info.get('scraper_leads', 'N/A')}",
        f"",
        f"--- Events ---",
        f"Next: {event_info.get('event_name', 'N/A')} @ {event_info.get('event_date', 'N/A')}",
        f"Venue: {event_info.get('venue', 'N/A')}",
        f"",
        f"--- Reports Sent ---",
    ]
    for orch, result in send_results.items():
        status = "OK" if result.get("sent") else ("skipped" if result.get("skipped") else "FAIL")
        lines.append(f"  {orch}: {status}")
    lines.append(f"")
    lines.append(f"Cycle complete in {time.time() - CYCLE_START:.1f}s")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
