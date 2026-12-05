#!/usr/bin/env python3
"""Working Nashville→Fresno search cycle template (Aug 11 2026 verified).

Key fixes applied:
- people.people has NO phone column; use people.phones table
- INSERT ... RETURNING id returns 2 lines; use first_line() helper
- Dedup uses LOWER() on both sides for case-insensitive city match
"""
import subprocess, json, time, os
from datetime import datetime

AGENT = "oliabo-nashville"
PIPELINE = "oliabo_nashville"
CITIES = ["Fresno", "Clovis", "Madera", "Visalia", "Tulare", "Hanford"]
STATE = "CA"
EVENT = "Dream Big Fresno (Aug 15, 2026)"
A2A_URL = "http://100.118.196.66:18087"
PGPASS = "Mem0ry_Wr1t3!2026"
TAXONOMIES = [
    "chiropractor", "dietitian", "nutritionist", "massage therapist",
    "acupuncturist", "physical therapist", "occupational therapist",
    "nurse practitioner", "registered nurse", "licensed practical nurse",
    "psychologist", "social worker", "midwife", "pharmacist", "optometrist",
]

def pg(sql, db="people_unified"):
    env = {"PGPASSWORD": PGPASS} if db == "ecosystem_central" else None
    cmd = ["psql", "-U", "successbrian", "-d", db, "-t", "-A", "-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
    if r.returncode != 0:
        return f"ERROR: {r.stderr.strip()[:300]}"
    return r.stdout.strip()

def first_line(s):
    if not s or s.startswith("ERROR"):
        return s
    lines = [l for l in s.split('\n') if l.strip()]
    return lines[0] if lines else s

def rpc(method, params):
    payload = json.dumps({"method": method, "params": params})
    cmd = ["curl", "-s", "-X", "POST", A2A_URL,
           "-H", "Content-Type: application/json", "-d", payload]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    try:
        return json.loads(r.stdout)
    except:
        return {"error": r.stdout[:200]}

def curl_json(url):
    cmd = ["curl", "-sL", "--compressed",
           "-A", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36", url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except:
        return None

def npi_query(city, taxonomy):
    url = f"https://npiregistry.cms.hhs.gov/api/?version=2.1&state={STATE}&city={city}&taxonomy_description={taxonomy}&limit=200&enumeration_type=NPI-1"
    return curl_json(url)

def safe(s):
    return s.replace("'", "''") if s else ""

def main():
    start = time.time()
    report = {
        "agent": AGENT,
        "cycle_type": "nashville_search_cycle",
        "event": EVENT,
        "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        "status": "running",
    }

    # A2A poll + heartbeat
    poll = rpc("message/poll", {"agent_id": AGENT})
    msgs = poll.get("result", [])
    if isinstance(msgs, dict):
        msgs = msgs.get("messages", [])
    report["a2a_messages_pending"] = len(msgs)
    hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    report["hub_status"] = hb.get("result", {}).get("status", hb.get("error", "unknown"))

    # Existing pipeline count
    existing_count = pg(f"""SELECT COUNT(*) FROM people.pipelines pl 
                            JOIN people.people p ON p.id = pl.person_id 
                            WHERE pl.pipeline = '{PIPELINE}';""")
    try:
        existing_count = int(existing_count) if existing_count and not existing_count.startswith("ERROR") else 0
    except:
        existing_count = 0
    report["pipeline_existing"] = existing_count

    # NPI discovery
    seen = set()
    new_leads = []
    total_results = 0
    for city in CITIES:
        for taxonomy in TAXONOMIES:
            data = npi_query(city, taxonomy)
            if not data or "results" not in data:
                continue
            results = data.get("results", [])
            total_results += len(results)
            for prov in results:
                basic = prov.get("basic", {})
                first = basic.get("first_name", "").strip()
                last = basic.get("last_name", "").strip()
                if not first or not last:
                    continue
                addr = None
                phone = ""
                for a in prov.get("addresses", []):
                    if a.get("address_purpose") == "LOCATION":
                        addr = a
                        phone = a.get("telephone_number", "").strip()
                        break
                city_found = addr.get("city", city) if addr else city
                if city_found.lower() not in [c.lower() for c in CITIES]:
                    continue
                key = f"{first}|{last}|{city_found.lower()}"
                if key in seen:
                    continue
                seen.add(key)
                new_leads.append({
                    "first_name": first, "last_name": last,
                    "city": city_found.title(), "state": addr.get("state", STATE) if addr else STATE,
                    "phone": phone, "occupation": taxonomy.title(),
                    "source": "nashville_search", "lead_score": 40,
                })
            time.sleep(0.4)

    report["npi_results_fetched"] = total_results
    report["unique_leads_found"] = len(new_leads)

    # Dedup
    to_insert = []
    for lead in new_leads:
        dup = pg(f"""SELECT p.id FROM people.people p 
                     JOIN people.pipelines pl ON p.id = pl.person_id 
                     WHERE pl.pipeline = '{PIPELINE}'
                     AND p.first_name = '{safe(lead['first_name'])}' 
                     AND p.last_name = '{safe(lead['last_name'])}' 
                     AND LOWER(p.city) = LOWER('{safe(lead['city'])}')
                     LIMIT 1;""")
        if dup and not dup.startswith("ERROR") and dup.strip():
            continue
        to_insert.append(lead)
    report["new_leads_after_dedup"] = len(to_insert)

    # Insert
    inserted = 0
    for lead in to_insert:
        f, l, c, s = map(lambda x: safe(x), [lead['first_name'], lead['last_name'], lead['city'], lead['state']])
        ph = safe(lead['phone'])
        occ = safe(lead['occupation'])
        score = lead['lead_score']

        r = pg(f"""INSERT INTO people.people 
                   (first_name, last_name, source, city, state, lead_score, occupation)
                   VALUES ('{f}', '{l}', 'nashville_search', '{c}', '{s}', {score}, '{occ}')
                   ON CONFLICT DO NOTHING RETURNING id;""")
        person_id = first_line(r).strip()
        if not person_id:
            continue
        inserted += 1

        if ph:
            pg(f"""INSERT INTO people.phones (person_id, phone, phone_type, source)
                   VALUES ('{person_id}', '{ph}', 'location', 'npi')
                   ON CONFLICT DO NOTHING;""")

        pg(f"""INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country)
               VALUES ('{person_id}', '{PIPELINE}', 'suspect', {score}, '{c}', '{s}', 'US')
               ON CONFLICT DO NOTHING;""")

    report["new_leads_inserted"] = inserted
    final_count = pg(f"""SELECT COUNT(*) FROM people.pipelines pl 
                         JOIN people.people p ON p.id = pl.person_id 
                         WHERE pl.pipeline = '{PIPELINE}';""")
    try:
        final_count = int(final_count) if final_count and not final_count.startswith("ERROR") else existing_count
    except:
        final_count = existing_count
    report["pipeline_final"] = final_count

    # Report
    report["status"] = "complete"
    report["duration_seconds"] = round(time.time() - start, 1)
    for orch in ["altair", "meghan-alpha"]:
        rpc("message/send", {"from": AGENT, "to": orch, "message": json.dumps(report)})

    env = {"PGPASSWORD": PGPASS}
    summary = f"Cycle: {inserted} new leads inserted, pipeline now {final_count}"
    details = json.dumps(report)
    pg(f"""INSERT INTO lead_scraper.agent_reports 
           (agent_name, report_type, summary, details)
           VALUES ('{AGENT}', 'cycle', '{safe(summary)}', '{safe(details)}'::jsonb);""",
          db="ecosystem_central")

    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
