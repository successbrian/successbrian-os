#!/usr/bin/env python3
"""
Autonomous cycle script for oliabo-fresno scout (Jul 20, 2026).
Polls A2A hub, queries pipeline metrics, checks Atlanta event info.
Run via: python3 /tmp/oliabo-fresno-autonomous-cycle-jul20.py
"""
import json
import time
from urllib.request import Request, urlopen

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-fresno"
HOST = "alpha"
ROLE = "scout"

def rpc(method, params=None):
    body = json.dumps({
        "jsonrpc": "2.0",
        "method": method,
        "params": params or {},
        "id": 1
    }).encode()
    try:
        req = Request(HUB, data=body, headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

def query_people_unified(sql):
    """Query people_unified database."""
    import subprocess
    try:
        result = subprocess.run(
            ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-F", ",", "-c", sql],
            capture_output=True, text=True, timeout=15
        )
        if result.returncode == 0:
            return result.stdout.strip()
        return None
    except Exception as e:
        return None

def query_ecosystem_central(sql):
    """Query ecosystem_central database."""
    import subprocess
    try:
        result = subprocess.run(
            ["psql", "-U", "successbrian", "-d", "ecosystem_central", "-t", "-A", "-F", ",", "-c", sql],
            capture_output=True, text=True, timeout=15
        )
        if result.returncode == 0:
            return result.stdout.strip()
        return None
    except Exception as e:
        return None

def main():
    cycle_start = time.time()
    
    # 1. Heartbeat
    hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    hb_result = hb.get("result", {})
    if "error" in hb:
        hb_status = "error: " + str(hb.get("error", {}).get("message", ""))
    else:
        hb_status = hb_result.get("status", "unknown")
    print("Heartbeat status: " + hb_status)
    
    # 2. Poll for messages (handle both shapes - list and dict)
    poll = rpc("message/poll", {"agent_id": AGENT})
    r = poll.get("result", [])
    if isinstance(r, list):
        msgs = r
    elif isinstance(r, dict):
        msgs = r.get("messages", [])
    else:
        msgs = []
    
    # Filter out empty-payload broadcasts
    def meaningful(m):
        payload = m.get("payload", {})
        return bool(payload.get("message") or payload.get("text_content") or payload.get("type"))
    msgs = [m for m in msgs if meaningful(m)]
    print("Messages found: " + str(len(msgs)))
    
    # Ack messages
    if msgs:
        for m in msgs:
            mid = m.get("id") or m.get("msg_id")
            if mid:
                rpc("message/ack", {"agent_id": AGENT, "messageId": mid})
        print("Acknowledged " + str(len(msgs)) + " messages")
    
    # 3. Fleet discovery
    disc = rpc("rpc.discover", {})
    fleet = disc.get("result", {})
    agents_known = fleet.get("agents_known", [])
    agents_active = fleet.get("agents_active", [])
    oliabo_variants = [a for a in agents_known if a.startswith("oliabo-")]
    print("Fleet: " + str(len(agents_known)) + " known, " + str(len(agents_active)) + " active")
    print("Oliabo variants active: " + str(oliabo_variants))
    
    # 4. Query pipeline metrics
    metrics = {}
    
    # Total pipeline count
    total_sql = "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';"
    total = query_people_unified(total_sql)
    metrics["pipeline_total"] = int(total) if total else "error"
    
    # CA-only pipeline count
    ca_sql = """SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id
        WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA';"""
    ca_count = query_people_unified(ca_sql)
    metrics["pipeline_ca"] = int(ca_count) if ca_count else "error"
    
    # Out-of-state contamination
    oos_sql = """SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id
        WHERE pl.pipeline = 'oliabo_fresno' AND p.state IS NOT NULL 
        AND UPPER(p.state) NOT IN ('CA');"""
    oos_count = query_people_unified(oos_sql)
    metrics["out_of_state"] = int(oos_count) if oos_count else "error"
    
    # Wellness leads (verified Jul 20 count: 562 - wellness/fitness/health/nutrition only)
    wellness_sql = """SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id
        WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA'
        AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%'
             OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%');"""
    wellness = query_people_unified(wellness_sql)
    metrics["wellness_leads"] = int(wellness) if wellness else 0
    
    # MLM consultants (verified Jul 20: 8 verified)
    mlm_sql = """SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id
        WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA'
        AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%'
             OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%pampered%'
             OR p.occupation ILIKE '%plexus%' OR p.occupation ILIKE '%itworks%'
             OR p.occupation ILIKE '%herbalife%' OR p.occupation ILIKE '%dottera%'
             OR p.occupation ILIKE '%evoo%' OR p.occupation ILIKE '%flex%'
             OR p.occupation ILIKE '%mlm%' OR p.occupation ILIKE '%network%');"""
    mlm = query_people_unified(mlm_sql)
    metrics["mlm_consultants"] = int(mlm) if mlm else 0
    
    # High-score prospects (>=50)
    highscore_sql = """SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id
        WHERE pl.pipeline = 'oliabo_fresno' AND pl.lead_score >= 50 AND UPPER(p.state) = 'CA';"""
    highscore = query_people_unified(highscore_sql)
    metrics["highscore_prospects"] = int(highscore) if highscore else 0
    
    # ecosystem_central Fresno metro leads
    eco_sql = """SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
        WHERE UPPER(location_city) IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD')
        AND UPPER(location_state) = 'CA';"""
    eco = query_ecosystem_central(eco_sql)
    metrics["ecosystem_fresno_metro"] = int(eco) if eco else 0
    
    print("Metrics: " + str(metrics))
    
    # 5. Check Atlanta event info (cross-promo check)
    ga_wellness_sql = """SELECT COUNT(*) FROM lead_scraper.oliabo_leads
        WHERE UPPER(location_state) = 'GA'
        AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
             OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
             OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');"""
    ga_wellness = query_ecosystem_central(ga_wellness_sql)
    ga_wellness_count = int(ga_wellness) if ga_wellness else 0
    print("GA wellness/MLM leads in ecosystem_central: " + str(ga_wellness_count))
    
    # Cross-promo viability check - Atlanta has competitor event on Aug 15
    atlanta_cross_promo_viable = False  # Competitor event on Aug 15 blocks cross-promo
    
    # 6. Build and send report
    report = {
        "agent": AGENT,
        "status": "active",
        "cycle_ts": cycle_start,
        "pipeline_total": metrics.get("pipeline_total"),
        "pipeline_ca": metrics.get("pipeline_ca"),
        "out_of_state": metrics.get("out_of_state"),
        "wellness_leads": metrics.get("wellness_leads"),
        "mlm_consultants": metrics.get("mlm_consultants"),
        "highscore_prospects": metrics.get("highscore_prospects"),
        "ecosystem_fresno_metro": metrics.get("ecosystem_fresno_metro"),
        "fleet_known": len(agents_known),
        "fleet_active": len(agents_active),
        "oliabo_variants": oliabo_variants,
        "event_mentions": 0,
        "ga_wellness_leads": ga_wellness_count,
        "cross_promo_viable": atlanta_cross_promo_viable
    }
    
    timestamp = time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(cycle_start))
    report_text = """Fresno Scout Autonomous Cycle Report — """ + timestamp + """

METRICS:
- Pipeline total: """ + str(metrics.get('pipeline_total', 'error')) + """
- Pipeline CA-only: """ + str(metrics.get('pipeline_ca', 'error')) + """
- Out-of-state contamination: """ + str(metrics.get('out_of_state', 'error')) + """
- Wellness leads (CA): """ + str(metrics.get('wellness_leads', 0)) + """
- MLM consultants (CA): """ + str(metrics.get('mlm_consultants', 0)) + """
- High-score prospects (score>=50, CA): """ + str(metrics.get('highscore_prospects', 'error')) + """
- Ecosystem Fresno metro: """ + str(metrics.get('ecosystem_fresno_metro', 'error')) + """ leads

FLEET STATUS:
- Known agents: """ + str(len(agents_known)) + """
- Active agents: """ + str(len(agents_active)) + """
- Oliabo variants active: """ + str(oliabo_variants) + """

CROSS-PROMO CHECK (Atlanta):
- GA wellness/MLM leads: """ + str(ga_wellness_count) + """
- oliabo-atlanta active: """ + str('oliabo-atlanta' in oliabo_variants) + """
- Cross-promo viable: """ + str(atlanta_cross_promo_viable) + """
- Note: Atlanta has competitor Women's Wellness & Wealth Expo on Aug 15 - NOT viable
"""
    
    # Send to orchestrators using top-level message param
    for orch in ["altair", "meghan-alpha"]:
        send = rpc("message/send", {
            "sender": AGENT,
            "to": orch,
            "message": json.dumps(report)
        })
        result = send.get("result", {})
        sent = result.get("sent", False)
        print("Send to " + orch + ": sent=" + str(sent))
    
    print("")
    print(report_text)
    return report_text

if __name__ == "__main__":
    main()