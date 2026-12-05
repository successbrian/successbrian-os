#!/usr/bin/env python3
"""
Atlanta Scout Fresh Discovery Script - Jul 20, 2026
Use ONLY when Atlanta pipeline has valid GA leads, not CA-contaminated ones.
Checks for contamination before inserting.
"""
import subprocess
import json
import time

def pg_count(db, sql):
    cmd = ["psql", "-U", "successbrian", "-d", db, "-t", "-A", "-c", sql]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return int(result.stdout.strip()) if result.returncode == 0 and result.stdout.strip() else 0

def curl_json(url):
    cmd = ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0', url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except:
        return None

# CHECK FOR GA CONTAMINATION FIRST - DO NOT RUN IF >0 GA LEADS
ga_check = pg_count("people_unified", """
    SELECT COUNT(*) FROM people.pipelines pl 
    JOIN people.people p ON pl.person_id = p.id 
    WHERE pl.pipeline = 'oliabo_atlanta' AND UPPER(p.state) = 'GA'
""")

if ga_check == 0:
    print("GA_CONTAMINATION|STOPPING|No GA leads in Atlanta pipeline - all CA contaminated")
    exit(1)

# If GA leads exist, discover more for cross-promo
cities = ["atlanta", "alpharetta", "roswell", "marietta", "decatur"]
taxonomies = ["nutritionist", "dietitian", "massage therapist"]

inserted = 0
for city in cities:
    for tax in taxonomies:
        url = f"https://npiregistry.cms.hhs.gov/api/?version=2.1&state=GA&city={city}&taxonomy_description={tax}&limit=200&enumeration_type=NPI-1"
        data = curl_json(url)
        if data:
            for p in data.get("results", []):
                basic = p.get("basic", {})
                first, last = basic.get("first_name", ""), basic.get("last_name", "")
                if first and last:
                    phone = ""
                    for a in p.get('addresses', []):
                        if a.get('address_type') == 'LOCATION':
                            phone = a.get('telephone_number', '')
                            break
                    safe_name = f"{first} {last}".replace("'", "''")
                    safe_phone = phone.replace("'", "''") if phone else ""
                    sql = f"INSERT INTO lead_scraper.oliabo_leads (city, full_name, email, phone, source, status, quality_score) VALUES ('{city.title()}', '{safe_name}', '', '{safe_phone}', 'npi_atlanta_discovery_ga', 'new', 50) ON CONFLICT DO NOTHING;"
                    subprocess.run(['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-c', sql], capture_output=True, timeout=15)
                    inserted += 1
        time.sleep(0.3)

print(f"DISCOVERY_COMPLETE|{inserted}_GA_providers_inserted")