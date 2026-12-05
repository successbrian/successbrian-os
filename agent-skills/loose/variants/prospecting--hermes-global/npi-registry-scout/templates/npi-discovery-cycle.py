#!/usr/bin/env python3
"""
NPI Registry Discovery Script — Cron-Mode Template
Fresno Metro (Optimized for autonomous scout cycles)
Updated Aug 8, 2026 — verified working pattern
"""
import json
import time
import subprocess

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-nashville"
HOST = "alpha"
ROLE = "scout"
ORCHESTRATORS = ["altair", "meghan-alpha"]
FRESNO_CITIES = ["fresno", "clovis", "madera", "visalia", "tulare", "hanford"]
EXTENDED_CITIES = FRESNO_CITIES + [
    "orange cove", "lemoore", "coalinga", "sanger", "corcoran",
    "chowchilla", "porterville", "exeter", "dinuba", "woodlake",
    "kerman", "reynolds", "three rivers", "lindsay", "parlier",
    "fowler", "kingsburg", "selma", "farmersville", "cutler"
]
NPI_TAXONOMIES = [
    "chiropractor", "nutritionist", "dietitian", "massage therapist",
    "acupuncturist", "physical therapist", "occupational therapist",
    "nurse practitioner", "registered nurse", "dentist", "pharmacist",
    "psychologist", "social worker", "midwife", "optometrist", "physician"
]

def rpc(method, params=None):
    body = json.dumps({
        "jsonrpc": "2.0", "method": method, "params": params or {}, "id": 1
    }).encode()
    try:
        r = subprocess.run(
            ["curl", "-s", "--max-time", "15", "-X", "POST", HUB,
             "-H", "Content-Type: application/json", "-d", body],
            capture_output=True, text=True, timeout=20
        )
        return json.loads(r.stdout)
    except Exception as e:
        return {"error": str(e), "result": {}}

def query_db(sql, db="people_unified"):
    cmd = ["psql", "-h", "127.0.0.1", "-p", "5432", "-U", "memory_writer",
           "-d", db, "-t", "-A", "-F", ",", "-c", sql]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception:
        return None

def title_case_name(name):
    if not name:
        return ""
    return " ".join(p.capitalize() for p in name.strip().split())

def load_existing_names(pipeline="oliabo_nashville", source="nashville_search"):
    sql = f"""SELECT LOWER(p.first_name), LOWER(p.last_name), LOWER(COALESCE(p.city, '')) 
             FROM people.people p 
             JOIN people.pipelines pl ON p.id = pl.person_id 
             WHERE pl.pipeline = '{pipeline}' 
               AND LOWER(p.source) = '{source}';"""
    result = query_db(sql)
    existing = set()
    if result:
        for line in result.split("\n"):
            parts = line.split(",")
            if len(parts) >= 3:
                existing.add((parts[0], parts[1], parts[2]))
    return existing

def batch_insert_people(leads, pipeline="oliabo_nashville"):
    if not leads:
        return 0
    
    # Full 33-column INSERT for people_unified.people
    # See skill references for verified column order
    COLUMNS = [
        "first_name", "last_name", "source", "sources", "city", "state", "country",
        "whatsapp", "primary_email", "lead_score", "msv_date", "msv_result",
        "maigret_date", "maigret_result", "searxng_date", "searxng_result",
        "tags", "deceased", "birthdate", "extra_data", "created_date", "last_contact",
        "mlm_companies", "status", "occupation", "smoker", "diabetic", "weightloss",
        "pain", "interests", "last_processed_by", "enriched_at", "relationship_to_deceased"
    ]
    
    values = []
    for lead in leads:
        fn = lead['first_name'].replace("'", "''")
        ln = lead['last_name'].replace("'", "''")
        city = lead['city'].title().replace("'", "''")
        state = lead.get('state', 'CA').replace("'", "''")
        occ = (lead.get('occupation') or '').replace("'", "''")
        score = lead.get('lead_score', 50)
        extra = json.dumps({"npi_taxonomy": occ, "discovered_by": "npi_cycle"}).replace("'", "''")
        # Build row: all 33 columns, booleans before text[] arrays
        values.append(
            f"('{fn}', '{ln}', 'nashville_search', '{{nashville_search}}', '{city}', '{state}', 'US',"
            f" '', '', {score}, NULL, NULL, NULL, NULL, NULL, NULL,"
            f" ARRAY[]::text[], false, NULL, '{extra}', NOW(), NULL,"
            f" ARRAY[]::text[], 'suspect', '{occ}', false, false, false, false,"
            f" ARRAY[]::text[], NULL, NULL, NULL)"
        )
    
    values_sql = ", ".join(values)
    sql = f"""INSERT INTO people.people 
              ({', '.join(COLUMNS)})
              VALUES {values_sql} 
              ON CONFLICT DO NOTHING 
              RETURNING id;"""
    
    result = query_db(sql)
    if not result:
        return 0
    
    person_ids = [line.strip() for line in result.split("\n") if line.strip().isdigit()]
    if not person_ids:
        return 0
    
    # Link to pipeline
    pipe_values = ", ".join([f"('{pid}', '{pipeline}', 'suspect')" for pid in person_ids])
    sql2 = f"""INSERT INTO people.pipelines (person_id, pipeline, status) 
               VALUES {pipe_values} 
               ON CONFLICT DO NOTHING;"""
    query_db(sql2)
    return len(person_ids)

def is_target_city(city_name):
    c = city_name.lower().strip()
    return c in EXTENDED_CITIES

def npi_discovery(pipeline="oliabo_nashville"):
    existing_names = load_existing_names(pipeline)
    new_leads = []
    checked = 0
    
    for city in FRESNO_CITIES:
        for taxonomy in NPI_TAXONOMIES:
            params = f"version=2.1&state=CA&city={city}&taxonomy_description={taxonomy}&limit=200&enumeration_type=NPI-1"
            url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
            
            try:
                r = subprocess.run(
                    ["curl", "-sL", "--compressed", "-A", "Mozilla/5.0", url],
                    capture_output=True, text=True, timeout=30
                )
                data = json.loads(r.stdout)
            except Exception:
                continue
            
            for provider in data.get("results", []):
                basic = provider.get("basic", {})
                first = title_case_name(basic.get("first_name", ""))
                last = title_case_name(basic.get("last_name", ""))
                if not first or not last:
                    continue
                
                loc_city = city
                for addr in provider.get("addresses", []):
                    if addr.get("address_purpose") == "LOCATION":
                        loc_city = addr.get("city", city).title()
                        break
                
                if not is_target_city(loc_city):
                    continue
                
                key = (first.lower(), last.lower(), loc_city.lower())
                if key not in existing_names:
                    new_leads.append({
                        "first_name": first,
                        "last_name": last,
                        "city": loc_city,
                        "state": "CA",
                        "occupation": taxonomy,
                        "lead_score": 50
                    })
                    existing_names.add(key)
                
                checked += 1
            
            time.sleep(0.3)
    
    return new_leads, checked

def main():
    # Re-register agent
    reg = rpc("agents/register", {
        "agentId": AGENT, "host": HOST, "role": ROLE,
        "metadata": {"capabilities": ["scout", "lead_generation", "fresno"]}
    })
    
    # Heartbeat
    hb = rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    
    # Poll messages
    poll = rpc("message/poll", {"agent_id": AGENT})
    r = poll.get("result", [])
    msgs = r if isinstance(r, list) else r.get("messages", [])
    for m in msgs:
        mid = m.get("id") or m.get("msg_id")
        if mid:
            rpc("message/ack", {"agent_id": AGENT, "messageId": mid})
    
    # Pipeline health
    pc = query_db("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_nashville'")
    print(f"Pipeline total: {pc}")
    
    # Discovery
    print("Running NPI discovery...", flush=True)
    npi_leads, npi_checked = npi_discovery()
    print(f"NPI checked: {npi_checked}, new candidates: {len(npi_leads)}")
    
    if npi_leads:
        inserted = batch_insert_people(npi_leads)
        print(f"Inserted: {inserted}")
    
    # Refresh count
    pc_after = query_db("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_nashville'")
    print(f"Pipeline total after: {pc_after}")
    
    # Report
    report = {
        "type": "search_cycle_report",
        "agent": AGENT,
        "status": "active",
        "pipeline_total": int(pc) if pc else 0,
        "pipeline_total_after": int(pc_after) if pc_after else 0,
        "npi_checked": npi_checked,
        "npi_new_candidates": len(npi_leads),
        "npi_inserted": inserted if npi_leads else 0
    }
    
    for orch in ORCHESTRATORS:
        rpc("message/send", {
            "from": AGENT,
            "to": orch,
            "message": json.dumps(report)
        })
    
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
