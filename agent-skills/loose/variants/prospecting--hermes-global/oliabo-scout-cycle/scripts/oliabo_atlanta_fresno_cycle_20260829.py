#!/usr/bin/env python3
"""
Oliabo Atlanta Search Cycle - Fresno Metro NPI Discovery
Target: Dream Big Fresno (Aug 15, 2026)
Source: atlanta_search
Pipeline: oliabo_atlanta
Cities: 24 cities in 75-mile radius
"""

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import psycopg2

# ========== CONFIGURATION ==========
AGENT = "oliabo-atlanta"
HOST = os.uname().nodename
ROLE = "scout"
HUB = "http://100.118.196.66:18087/"

# 24 cities in 75-mile Fresno metro radius
CITIES = [
    "fresno", "clovis", "madera", "visalia", "tulare", "hanford",
    "orange cove", "lemoore", "coalinga", "sanger", "corcoran", "chowchilla",
    "porterville", "exeter", "dinuba", "woodlake", "kerman", "lindsay",
    "parlier", "fowler", "kingsburg", "selma", "farmersville", "cutler"
]

# Edge taxonomies (per Aug 28, 2026 verified productive)
EDGE_TAXONOMIES = [
    "counselor",
    "addiction counselor",
    "mental health counselor",
    "school counselor",
    "pastoral counselor",
    "professional counselor",
    "marriage and family therapist",
    "behavior analyst",
    "health educator",
    "optometrist",
    "audiologist",
    "athletic trainer",
    "occupational therapist",
    "speech-language pathologist",
    "podiatrist",
    "physical therapist",
]

LIMIT = 200
SKIP_PAGES = [0, 200, 400]  # 3 pages per combo
DELAY = 0.3
MAX_WORKERS = 8

# ========== DATABASE CONNECTION ==========
PG_CONN_PEOPLE = "host=/var/run/postgresql dbname=people_unified user=successbrian"
PG_CONN_ECO = "host=127.0.0.1 dbname=ecosystem_central user=memory_writer"

# ========== RPC HELPER ==========
def rpc(method, params):
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    try:
        r = subprocess.run(
            ["curl", "-s", "-X", "POST", "-H", "Content-Type: application/json", "-d", payload, HUB],
            capture_output=True, text=True, timeout=15
        )
        if r.returncode != 0:
            return {"error": f"curl failed: {r.stderr}"}
        return json.loads(r.stdout)
    except Exception as e:
        return {"error": str(e)}

# ========== DATABASE HELPERS ==========
def pg_query(conn_str, sql):
    """Execute SQL query and return results."""
    try:
        if "ecosystem_central" in conn_str:
            env = {"PGPASSWORD": "Mem0ry_Wr1t3!2026"}
            r = subprocess.run(
                ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central", "-t", "-A", "-c", sql],
                capture_output=True, text=True, timeout=15, env=env
            )
        else:
            r = subprocess.run(
                ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-c", sql],
                capture_output=True, text=True, timeout=15
            )
        if r.returncode != 0:
            raise Exception(f"psql failed: {r.stderr}")
        return r.stdout.strip()
    except Exception as e:
        print(f"  DB ERROR: {e}")
        return None

def pg_execute(conn_str, sql):
    """Execute SQL command and commit."""
    try:
        if "ecosystem_central" in conn_str:
            env = {"PGPASSWORD": "Mem0ry_Wr1t3!2026"}
            r = subprocess.run(
                ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central", "-c", sql],
                capture_output=True, text=True, timeout=15, env=env
            )
        else:
            r = subprocess.run(
                ["psql", "-U", "successbrian", "-d", "people_unified", "-c", sql],
                capture_output=True, text=True, timeout=15
            )
        if r.returncode != 0:
            raise Exception(f"psql failed: {r.stderr}")
        return r.rowcount if hasattr(r, 'rowcount') else 0
    except Exception as e:
        print(f"  DB ERROR: {e}")
        return 0

# ========== NPI API FETCH ==========
def fetch_npi_api(city, taxonomy, skip):
    url = f"https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city={city.replace(' ', '+')}&taxonomy_description={taxonomy.replace(' ', '+')}&limit={LIMIT}&skip={skip}&enumeration_type=NPI-1"
    try:
        r = subprocess.run(
            ["curl", "-sL", "--compressed", "-A", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36", url],
            capture_output=True, text=True, timeout=30
        )
        raw = r.stdout
        if not raw or raw[0] != '{':
            return []
        data = json.loads(raw)
        return data.get("results", [])
    except Exception as e:
        print(f"  ERROR fetching {city} {taxonomy} skip={skip}: {e}")
        return []

def extract_provider(prov):
    """Extract and clean provider data from NPI API response."""
    try:
        basic = prov.get("basic", {}) or {}
        first = (basic.get("first_name") or "").strip()
        last = (basic.get("last_name") or "").strip()
        if not first or not last:
            return None
        
        # Convert ALL CAPS to Title Case
        first = first.title() if first.isupper() else first
        last = last.title() if last.isupper() else last
        
        taxonomies = prov.get("taxonomies", [])
        occ = "Unknown"
        if taxonomies and len(taxonomies) > 0:
            tax0 = taxonomies[0]
            if isinstance(tax0, dict):
                occ = tax0.get("desc", "Unknown")
        
        phone = ""
        city = ""
        for addr in prov.get("addresses", []):
            if isinstance(addr, dict) and addr.get("address_purpose") == "LOCATION":
                phone = addr.get("telephone_number", "") or ""
                city_val = addr.get("city", "") or ""
                city = city_val.title() if isinstance(city_val, str) else ""
                break
        
        npi = basic.get("number", "")
        
        return {
            "first_name": first,
            "last_name": last,
            "occupation": str(occ)[:200],
            "phone": str(phone),
            "city": str(city),
            "npi": str(npi)
        }
    except Exception as e:
        print(f"  ERROR extracting provider: {e}")
        return None

# ========== MAIN ==========
def main():
    print(f"=== {AGENT} Fresno Metro NPI Cycle Started ===")
    print(f"Host: {HOST}, Role: {ROLE}")
    print(f"Cities: {len(CITIES)}, Taxonomies: {len(EDGE_TAXONOMIES)}, Pages: {len(SKIP_PAGES)}")
    
    # 1. Pre-load existing NPIs and names for dedup
    print("\n[1/6] Loading existing NPIs and names for dedup...")
    existing_npis = set()
    existing_names = set()
    
    # Load existing NPIs
    npi_result = pg_query(PG_CONN_PEOPLE, """
        SELECT extra_data->>'npi' FROM people.people
        WHERE source='atlanta_search' AND extra_data->>'npi' IS NOT NULL
    """)
    if npi_result:
        for line in npi_result.split('\\n'):
            line = line.strip()
            if line:
                existing_npis.add(line)
    print(f"  Existing NPIs (atlanta_search): {len(existing_npis)}")
    
    # Load existing name+city combos
    names_result = pg_query(PG_CONN_PEOPLE, """
        SELECT LOWER(first_name), LOWER(last_name), LOWER(city) FROM people.people
        WHERE source='atlanta_search' AND state='CA'
    """)
    if names_result:
        for line in names_result.split('\\n'):
            line = line.strip()
            if line:
                parts = line.split('|')
                if len(parts) >= 3:
                    existing_names.add((parts[0], parts[1], parts[2]))
    print(f"  Existing name+city combos (atlanta_search): {len(existing_names)}")
    
    # 2. Generate all query combinations
    combos = [(tax, city, skip) for tax in EDGE_TAXONOMIES for city in CITIES for skip in SKIP_PAGES]
    print(f"\n[2/6] Total API queries to execute: {len(combos)}")
    
    # 3. Execute NPI API queries in parallel
    print("[3/6] Fetching NPI data...")
    all_providers = []
    completed = 0
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(fetch_npi_api, city, tax, skip): (tax, city, skip) for tax, city, skip in combos}
        for future in as_completed(futures):
            tax, city, skip = futures[future]
            try:
                results = future.result()
                for prov in results:
                    rec = extract_provider(prov)
                    if rec:
                        rec["taxonomy"] = tax
                        all_providers.append(rec)
            except Exception as e:
                print(f"  ERROR in future {tax}/{city}/{skip}: {e}")
            
            completed += 1
            if completed % 50 == 0:
                print(f"  Progress: {completed}/{len(combos)} queries completed")
    
    print(f"  Total provider records fetched: {len(all_providers)}")
    
    # 4. In-memory dedup
    print("\n[4/6] Deduplicating...")
    new_providers = []
    dup_npi = 0
    dup_name = 0
    
    for p in all_providers:
        if p["npi"] in existing_npis:
            dup_npi += 1
            continue
        name_key = (p["first_name"].lower(), p["last_name"].lower(), p["city"].lower())
        if name_key in existing_names:
            dup_name += 1
            continue
        new_providers.append(p)
        existing_npis.add(p["npi"])
        existing_names.add(name_key)
    
    print(f"  Dups by NPI: {dup_npi}, Dups by name+city: {dup_name}")
    print(f"  Net new providers to insert: {len(new_providers)}")
    
    if not new_providers:
        print("\n[5/6] No new leads - cycle complete")
        return 0
    
    # 5. Insert new leads
    print("\n[5/6] Inserting new leads...")
    inserted = 0
    pipeline_linked = 0
    
    for p in new_providers:
        extra_data = {"npi": p["npi"], "phone": p["phone"], "source_taxonomy": p["taxonomy"]}
        
        # Insert person
        person_id_result = pg_query(PG_CONN_PEOPLE, f"""
            INSERT INTO people.people 
            (first_name, last_name, source, city, state, lead_score, occupation, status, extra_data, created_date)
            VALUES ('{p["first_name"].replace("'", "''")}', '{p["last_name"].replace("'", "''")}', 'atlanta_search',
                    '{p["city"].replace("'", "''")}', 'CA', 55, '{p["occupation"].replace("'", "''")}', 'suspect', 
                    '{json.dumps(extra_data).replace("'", "''")}'::jsonb, NOW())
            ON CONFLICT DO NOTHING
            RETURNING id
        """)
        
        if not person_id_result:
            continue
            
        # Extract person_id from result (handle multiline RETURNING)
        lines = [l for l in person_id_result.split('\\n') if l.strip()]
        if not lines:
            continue
        person_id = lines[0].strip()
        
        inserted += 1
        
        # Link to pipeline
        pg_execute(PG_CONN_PEOPLE, f"""
            INSERT INTO people.pipelines 
            (person_id, pipeline, status, lead_score, city, state, country, entry_method, notes, date_entered, created_at)
            VALUES ('{person_id}', 'oliabo_atlanta', 'suspect', 55,
                    '{p["city"].replace("'", "''")}', 'CA', 'US', 'npi_atlanta_search_cycle',
                    '{json.dumps({{"npi": p["npi"], "taxonomy": p["taxonomy"]}).replace("'", "''")}'::jsonb', NOW(), NOW())
            ON CONFLICT DO NOTHING
        """)
        pipeline_linked += 1
        
        # Insert phone if present
        if p["phone"]:
            pg_execute(PG_CONN_PEOPLE, f"""
                INSERT INTO people.phones (person_id, phone, phone_type, source)
                VALUES ('{person_id}', '{p["phone"].replace("'", "''")}', 'location', 'npi')
                ON CONFLICT DO NOTHING
            """)
        
        if inserted % 100 == 0:
            print(f"  Committed {inserted} inserts...")
    
    print(f"  People inserted: {inserted}")
    print(f"  Pipeline links created: {pipeline_linked}")
    
    # 6. Get final pipeline count
    print("\n[6/6] Getting final pipeline metrics...")
    pipeline_total_result = pg_query(PG_CONN_PEOPLE, "SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta'")
    pipeline_total = int(pipeline_total_result) if pipeline_total_result and pipeline_total_result.isdigit() else 0
    
    state_breakdown_result = pg_query(PG_CONN_PEOPLE, "SELECT state, COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta' GROUP BY state ORDER BY COUNT(*) DESC LIMIT 5")
    state_breakdown = {}
    if state_breakdown_result:
        for line in state_breakdown_result.split('\\n'):
            if line.strip():
                parts = line.split('|')
                if len(parts) >= 2:
                    state_breakdown[parts[0]] = int(parts[1]) if parts[1].isdigit() else 0
    
    # 7. Report
    report = {
        "type": "search_cycle_report",
        "agent": AGENT,
        "status": "active",
        "cycle_ts": int(time.time()),
        "source": "atlanta_search",
        "pipeline": "oliabo_atlanta",
        "event": "Dream Big Fresno (Aug 15, 2026)",
        "cities_queried": len(CITIES),
        "taxonomies_queried": len(EDGE_TAXONOMIES),
        "api_queries": len(combos),
        "providers_fetched": len(all_providers),
        "dup_npi": dup_npi,
        "dup_name": dup_name,
        "new_leads_inserted": inserted,
        "pipeline_links_created": pipeline_linked,
        "pipeline_total": pipeline_total,
        "state_breakdown": state_breakdown,
        "timestamp": time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())
    }
    
    print(f"\n=== CYCLE COMPLETE ===")
    print(f"New leads inserted: {inserted}")
    print(f"Pipeline total: {pipeline_total}")
    print(f"State breakdown: {state_breakdown}")
    
    # Send to A2A hub
    print("\n[Reporting] Sending to A2A hub...")
    for orch in ["altair", "meghan-alpha"]:
        resp = rpc("message/send", {"from": AGENT, "to": orch, "message": json.dumps(report)})
        print(f"  {orch}: {resp.get('result', resp.get('error', 'unknown'))}")
    
    # Insert to agent_reports (ecosystem_central)
    print("[Reporting] Inserting to agent_reports...")
    env = os.environ.copy()
    env["PGPASSWORD"] = "Mem0ry_Wr1t3!2026"
    summary = f"Atlanta search Fresno cycle: {inserted} new leads, pipeline={pipeline_total}"
    details = json.dumps(report).replace("'", "''")
    sql = f"""INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary, details)
              VALUES ('{AGENT}', 'search_cycle', '{summary.replace("'", "''")}', '{details}'::jsonb);"""
    
    subprocess.run(
        ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central", "-c", sql],
        capture_output=True, text=True, timeout=15, env=env
    )
    print("  agent_reports INSERT complete")
    
    return inserted

if __name__ == "__main__":
    sys.exit(main())