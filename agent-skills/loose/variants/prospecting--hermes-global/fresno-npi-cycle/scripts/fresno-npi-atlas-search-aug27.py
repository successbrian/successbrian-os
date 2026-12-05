#!/usr/bin/env python3
"""
Fresno NPI Discovery Cycle — Oliabo Atlanta Search (Aug 27, 2026)
Dream Big Fresno - Aug 15, 2026
Territory: Fresno, Clovis, Madera, Visalia, Tulare, Hanford (75-mile radius)

Usage: Write to /tmp/ then execute: python3 /tmp/fresno-npi-atlas-search-aug27.py
"""
import json
import subprocess
import time
import urllib.parse
import urllib.request
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configuration
HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-fresno"
PIPELINE = "oliabo_atlanta"
SOURCE = "atlanta_search"
STATE = "CA"
CITIES = ["fresno", "clovis", "madera", "visalia", "tulare", "hanford"]

# Wellness taxonomies for Dream Big Fresno
TAXONOMIES = [
    "chiropractor",
    "dietitian",
    "nutritionist",
    "massage therapist",
    "physical therapist",
    "physician",
    "nurse practitioner",
    "acupuncturist",
    "health coach",
    "wellness coach",
    "yoga instructor",
    "personal trainer",
    "fitness instructor",
    "holistic health practitioner",
    "naturopath",
    "herbalist",
    "licensed clinical social worker",
    "marriage and family therapist",
    "licensed professional counselor",
    "mental health counselor",
]

def rpc(method, params=None):
    """JSON-RPC call to A2A hub"""
    body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params or {}, "id": 1}).encode()
    req = urllib.request.Request(HUB, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        return {"error": str(e), "result": {}}

def pg_query(sql, timeout=60):
    """Execute SELECT query on people_unified via psql"""
    cmd = ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        print(f"PG ERROR: {r.stderr[:200]}")
        return ""
    return r.stdout.strip()

def pg_exec(sql, timeout=120):
    """Execute DML/DDL on people_unified via psql"""
    cmd = ["psql", "-U", "successbrian", "-d", "people_unified", "-c", sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        print(f"PG EXEC ERROR: {r.stderr[:200]}")
    return r.returncode == 0

def fetch_npi_city_taxonomy(city, taxonomy):
    """Fetch NPI providers for a city+taxonomy combination using curl"""
    params = urllib.parse.urlencode({
        "version": "2.1",
        "state": "CA",
        "city": city,
        "taxonomy_description": taxonomy,
        "limit": "200",
        "enumeration_type": "NPI-1"
    })
    url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
    
    # Use curl via subprocess (urllib fails against NPI API)
    cmd = ["curl", "-sL", "--compressed", "-A", "Mozilla/5.0", url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    if r.returncode != 0:
        return []
    
    try:
        data = json.loads(r.stdout)
        return data.get("results", [])
    except json.JSONDecodeError:
        return []

def parse_provider(provider, city, taxonomy):
    """Parse NPI provider into lead dict"""
    basic = provider.get("basic", {})
    first = basic.get("first_name", "").strip()
    last = basic.get("last_name", "").strip()
    
    if not first or not last:
        return None
    
    # Get phone from LOCATION address (address_purpose, not address_type)
    phone = ""
    for addr in provider.get("addresses", []):
        if addr.get("address_purpose") == "LOCATION":
            phone = addr.get("telephone_number", "").strip()
            break
    
    # Credentials/taxonomy as occupation
    taxonomies = provider.get("taxonomies", [])
    occupation = taxonomy
    if taxonomies:
        desc = taxonomies[0].get("desc", "")
        if desc:
            occupation = desc
    
    return {
        "first_name": first,
        "last_name": last,
        "city": city.title(),
        "state": STATE,
        "phone": phone,
        "occupation": occupation,
        "taxonomy": taxonomy,
        "source": SOURCE,
        "lead_score": 55,
        "npi": basic.get("number", ""),
    }

def main():
    print(f"=== Oliabo Atlanta Search Cycle - Fresno Metro - {datetime.now().isoformat()} ===")
    print(f"Agent: {AGENT} | Pipeline: {PIPELINE} | Event: Dream Big Fresno (Aug 15, 2026)")
    
    # Phase 1: A2A Hub - Register, heartbeat, poll
    print("\n[Phase 1] A2A Hub Operations")
    rpc("agents/register", {
        "agentId": AGENT,
        "host": "alpha",
        "role": "scout",
        "metadata": {"pipeline": PIPELINE, "event": "Dream Big Fresno 2026-08-15", "territory": "CA-Fresno-metro"}
    })
    rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})
    
    poll = rpc("message/poll", {"agent_id": AGENT})
    r = poll.get("result", [])
    msgs = r if isinstance(r, list) else r.get("messages", [])
    if msgs:
        msg_ids = [m.get("id") or m.get("msg_id") for m in msgs if m.get("id") or m.get("msg_id")]
        if msg_ids:
            rpc("message/ack", {"agent_id": AGENT, "messageId": msg_ids[0]})
    
    # Phase 2: Pipeline Audit
    print("\n[Phase 2] Pipeline Audit")
    pipeline_count = pg_query(f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{PIPELINE}';")
    print(f"  Current pipeline (oliabo_atlanta): {pipeline_count}")
    
    # Phase 3: NPI Discovery (parallel)
    print("\n[Phase 3] NPI Registry Discovery")
    all_leads = []
    total_fetched = 0
    
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {}
        for city in CITIES:
            for tax in TAXONOMIES:
                fut = executor.submit(fetch_npi_city_taxonomy, city, tax)
                futures[fut] = (city, tax)
        
        for fut in as_completed(futures):
            city, tax = futures[fut]
            providers = fut.result()
            total_fetched += len(providers)
            
            for prov in providers:
                lead = parse_provider(prov, city, tax)
                if lead:
                    all_leads.append(lead)
    
    print(f"  Total providers fetched: {total_fetched}")
    print(f"  Parsed leads: {len(all_leads)}")
    
    # Phase 4: Batch Insert with SQL-level dedup
    print("\n[Phase 4] Batch Insert into people_unified")
    new_count = 0
    if all_leads:
        # Create temp table
        pg_exec("""
            DROP TABLE IF EXISTS _fresno_leads;
            CREATE TEMP TABLE _fresno_leads (
                first_name text, last_name text, city text, state text,
                phone text, occupation text, source text, lead_score smallint,
                npi text, extra_data jsonb
            ) ON COMMIT DROP;
        """)
        
        # Bulk load via COPY
        copy_lines = []
        for lead in all_leads:
            extra = json.dumps({
                "npi": lead["npi"],
                "phone": lead["phone"],
                "taxonomy": lead["taxonomy"]
            })
            copy_lines.append(f"{lead['first_name']}\t{lead['last_name']}\t{lead['city']}\t{lead['state']}\t{lead['phone']}\t{lead['occupation']}\t{lead['source']}\t{lead['lead_score']}\t{lead['npi']}\t{extra}")
        
        copy_data = "\n".join(copy_lines)
        p = subprocess.Popen(
            ["psql", "-U", "successbrian", "-d", "people_unified", "-c", "\\copy _fresno_leads FROM STDIN;"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        p.communicate(input=copy_data.encode(), timeout=60)
        
        # Insert new people with SQL-level dedup (NPI + name+city)
        now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        insert_people = f"""
            INSERT INTO people.people (
                first_name, last_name, source, sources, city, state, country,
                whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result,
                searxng_date, searxng_result, tags, deceased, birthdate, extra_data,
                created_date, last_contact, mlm_companies, status, occupation, smoker, diabetic, weightloss, pain,
                interests, last_processed_by, enriched_at, relationship_to_deceased
            )
            SELECT s.first_name, s.last_name, s.source, ARRAY[s.source], s.city, s.state, 'US',
                NULL, NULL, s.lead_score, NULL, NULL, NULL, NULL, NULL, NULL,
                ARRAY[]::text[], false, NULL, s.extra_data,
                '{now}', NULL, ARRAY[]::text[], NULL, s.occupation,
                NULL, NULL, NULL, NULL,
                ARRAY[]::text[], NULL, NULL, NULL
            FROM _fresno_leads s
            WHERE s.npi != '' AND s.npi IS NOT NULL
              AND NOT EXISTS (SELECT 1 FROM people.people p
                  WHERE p.extra_data->>'npi' = s.npi AND p.state = 'CA')
              AND NOT EXISTS (SELECT 1 FROM people.people p
                  WHERE LOWER(p.first_name) = LOWER(s.first_name)
                    AND LOWER(p.last_name) = LOWER(s.last_name)
                    AND LOWER(p.city) = LOWER(s.city)
                    AND p.state = 'CA')
              AND LOWER(s.city) IN ({','.join(f"'{c}'" for c in CITIES)})
            ON CONFLICT DO NOTHING
            RETURNING id;
        """
        r = subprocess.run(["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-c", insert_people],
                          capture_output=True, text=True, timeout=180)
        
        new_ids = []
        if r.returncode == 0 and r.stdout.strip():
            for line in r.stdout.strip().split("\n"):
                if line.strip().isdigit():
                    new_ids.append(int(line.strip()))
        
        new_count = len(new_ids)
        print(f"  New people inserted: {new_count}")
        
        if new_count > 0:
            # Insert phones
            pg_exec(f"""
                INSERT INTO people.phones (person_id, phone, phone_type, source)
                SELECT n.person_id, n.phone, 'location', 'npi'
                FROM (
                    SELECT p.id as person_id, s.phone
                    FROM people.people p
                    JOIN _fresno_leads s ON p.first_name = s.first_name
                        AND p.last_name = s.last_name
                        AND LOWER(p.city) = LOWER(s.city)
                        AND p.source = 'atlanta_search'
                ) n
                WHERE n.phone IS NOT NULL AND n.phone != ''
                ON CONFLICT DO NOTHING;
            """)
            
            # Link to pipeline
            pg_exec(f"""
                INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country, entry_method, date_entered, created_at, updated_at)
                SELECT n.person_id, '{PIPELINE}', 'suspect', n.lead_score, n.city, 'CA', 'US', 'npi_fresno_atlanta_aug27', NOW(), NOW(), NOW()
                FROM (
                    SELECT p.id as person_id, s.lead_score, s.city
                    FROM people.people p
                    JOIN _fresno_leads s ON p.first_name = s.first_name
                        AND p.last_name = s.last_name
                        AND LOWER(p.city) = LOWER(s.city)
                        AND p.source = 'atlanta_search'
                ) n
                WHERE NOT EXISTS (
                    SELECT 1 FROM people.pipelines pl WHERE pl.person_id = n.person_id AND pl.pipeline = '{PIPELINE}'
                )
                ON CONFLICT DO NOTHING;
            """)
    
    # Phase 5: Orphan Reconciliation
    print("\n[Phase 5] Orphan Reconciliation")
    pg_exec(f"""
        INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country, entry_method, date_entered, created_at, updated_at)
        SELECT p.id, '{PIPELINE}', 'suspect', GREATEST(COALESCE(p.lead_score, 50), 50),
               p.city, p.state, 'US', 'orphan_reconciliation_aug27', NOW(), NOW(), NOW()
        FROM people.people p
        WHERE p.source = '{SOURCE}'
          AND p.state = 'CA'
          AND LOWER(p.city) IN ({','.join(f"'{c}'" for c in CITIES)})
          AND NOT EXISTS (SELECT 1 FROM people.pipelines pl WHERE pl.person_id = p.id AND pl.pipeline = '{PIPELINE}')
        ON CONFLICT DO NOTHING;
    """)
    
    # Get final pipeline count
    final_count = pg_query(f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{PIPELINE}';")
    
    # City breakdown
    city_breakdown = pg_query(f"""
        SELECT LOWER(p.city), COUNT(*) FROM people.pipelines pl
        JOIN people.people p ON p.id = pl.person_id
        WHERE pl.pipeline = '{PIPELINE}' AND p.state = 'CA'
        GROUP BY LOWER(p.city) ORDER BY COUNT(*) DESC;
    """, timeout=60)
    
    print(f"\n=== Cycle Complete ===")
    print(f"New leads inserted: {new_count}")
    print(f"Pipeline total: {final_count}")
    print(f"City breakdown:\n{city_breakdown}")
    
    # Phase 6: Report to A2A Hub
    print("\n[Phase 6] A2A Report Delivery")
    report = {
        "type": "search_cycle_report",
        "agent": AGENT,
        "pipeline": PIPELINE,
        "status": "active",
        "messages_found": len(msgs),
        "cycle_ts": time.time(),
        "event": "Dream Big Fresno 2026-08-15",
        "new_leads": new_count,
        "pipeline_total": final_count,
        "city_breakdown": city_breakdown,
        "source": SOURCE,
        "territory": "Fresno, Clovis, Madera, Visalia, Tulare, Hanford"
    }
    
    # Send to orchestrators (use 'from' parameter, not 'sender')
    for orch in ["altair", "meghan-alpha"]:
        result = rpc("message/send", {"from": AGENT, "to": orch, "message": json.dumps(report)})
        sent = result.get('result', {}).get('sent', False)
        delivery = result.get('result', {}).get('delivery', 'unknown')
        print(f"  -> {orch}: {sent} (delivery: {delivery})")
    
    # Also write to agent_reports in ecosystem_central
    report_sql = f"""
        INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary, details, created_at)
        VALUES ('{AGENT}', 'search_cycle', 'Fresno NPI discovery cycle complete', 
                '{json.dumps(report).replace("'", "''")}'::jsonb, NOW());
    """
    env = {"PGPASSWORD": "Mem0ry_Wr1t3!2026"}
    subprocess.run(["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central", "-c", report_sql],
                   capture_output=True, env=env, timeout=10)
    
    print(f"\n=== DONE ===")
    return new_count

if __name__ == "__main__":
    main()