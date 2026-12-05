#!/usr/bin/env python3
"""
Atlanta cross-promo verification script for oliabo-fresno scout.
Checks Atlanta pipeline status and GA wellness/MLM leads.
Run via: python3 /tmp/atlanta-verification.py
"""
import json
from urllib.request import Request, urlopen

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-fresno"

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
    import subprocess
    result = subprocess.run(
        ["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-F", ",", "-c", sql],
        capture_output=True, text=True, timeout=15
    )
    if result.returncode == 0:
        return result.stdout.strip()
    return None

def query_ecosystem_central(sql):
    import subprocess
    result = subprocess.run(
        ["psql", "-U", "successbrian", "-d", "ecosystem_central", "-t", "-A", "-F", ",", "-c", sql],
        capture_output=True, text=True, timeout=15
    )
    if result.returncode == 0:
        return result.stdout.strip()
    return None

def main():
    print("=== ATLANTA CROSS-PROMO VERIFICATION ===")
    
    # Check Atlanta pipeline
    atlanta_total = query_people_unified("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';")
    print(f"Atlanta pipeline total: {atlanta_total}")
    
    atlanta_ga = query_people_unified("SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_atlanta' AND UPPER(p.state) = 'GA';")
    print(f"GA leads in Atlanta pipeline: {atlanta_ga}")
    
    atlanta_ca = query_people_unified("SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_atlanta' AND UPPER(p.state) = 'CA';")
    print(f"CA contamination in Atlanta pipeline: {atlanta_ca}")
    
    # GA wellness/MLM in ecosystem_central
    ga_total = query_ecosystem_central("""SELECT COUNT(*) FROM lead_scraper.oliabo_leads
        WHERE UPPER(location_state) = 'GA' AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' OR notes ILIKE '%nutrition%');""")
    print(f"GA wellness/MLM in ecosystem_central: {ga_total}")
    
    ga_emails = query_ecosystem_central("""SELECT COUNT(*) FROM lead_scraper.oliabo_leads
        WHERE UPPER(location_state) = 'GA' AND email IS NOT NULL AND email != '' AND email != 'email_needed' AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%');""")
    print(f"GA wellness/MLM with valid emails: {ga_emails}")
    
    # Check Aug 15 events
    aug15 = query_people_unified("SELECT event_name, city, state FROM people.events WHERE event_date = '2026-08-15';")
    print(f"Aug 15 events: {aug15}")
    
    # Determine viability
    ga_leads = int(ga_total) if ga_total else 0
    viable = ga_leads >= 10 and int(atlanta_ga) > 0 if atlanta_ga else False
    print(f"\nCross-promo viable: {viable}")

if __name__ == "__main__":
    main()