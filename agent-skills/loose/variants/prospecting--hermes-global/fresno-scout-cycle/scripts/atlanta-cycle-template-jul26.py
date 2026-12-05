#!/usr/bin/env python3
"""
Atlanta Scout Cycle Template - Jul 26, 2026
Demonstrates proper cron-mode execution pattern
Run via: python3 /tmp/atlanta-cycle-template-jul26.py
"""
import subprocess
import json
import time
from datetime import datetime

def psql_query(sql, db='ecosystem_central'):
    """Query PostgreSQL - works in Unix socket mode with successbrian role"""
    r = subprocess.run(['psql', '-U', 'successbrian', '-d', db, '-t', '-A', '-c', sql],
                       capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        return f"ERROR: {r.stderr.strip()[:100]}"
    return r.stdout.strip()

def psql_insert(sql):
    """Insert into PostgreSQL - use for ecosystem_central writes"""
    r = subprocess.run(['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-c', sql],
                       capture_output=True, text=True, timeout=15)
    return r.returncode == 0

def curl_json(url):
    """Fetch JSON via curl - handles URL encoding automatically"""
    cmd = ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except:
        return None

# === FRESNO METRO CITIES ===
METRO_CITIES = ['fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford']

# === WELLNESS TAXONOMIES (single-word to avoid URL encoding issues) ===
TAXONOMIES = ["nutritionist", "dietitian", "wellness", "fitness"]

# === NPI DISCOVERY ===
npi_inserted = 0
for city in METRO_CITIES:
    for taxonomy in TAXONOMIES:
        url = f"https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city={city}&taxonomy_description={taxonomy}&limit=200&enumeration_type=NPI-1"
        
        data = curl_json(url)
        if not data:
            continue
        
        for provider in data.get("results", []):
            basic = provider.get("basic", {})
            first = basic.get("first_name", "")
            last = basic.get("last_name", "")
            if not first or not last:
                continue
            
            # Extract phone using correct field names
            phone = ""
            for addr in provider.get('addresses', []):
                if addr.get('address_purpose') == 'LOCATION':
                    phone = addr.get('telephone_number', '').replace("'", "''")
                    break
            
            safe_name = f"{first} {last}".replace("'", "''")
            safe_city = city.title()
            
            sql = f"INSERT INTO lead_scraper.oliabo_leads (location_city, full_name, email, phone, source, notes, status, quality_score) VALUES ('{safe_city}', '{safe_name}', '', '{phone}', 'npi_fresno_metro', 'NPI: {taxonomy}', 'new', 50) ON CONFLICT DO NOTHING;"
            if psql_insert(sql):
                npi_inserted += 1
        
        time.sleep(0.3)  # Rate limit

print(f"NPI_DISCOVERY|{npi_inserted}_providers_inserted")

# === REPORT TO AGENT_REPORTS (if you have access) OR just output for manual logging ===
# Note: agent_reports requires memory_writer role
report = {
    "cycle_date": "2026-07-26",
    "agent": "oliabo-atlanta",
    "event_target": "Dream Big Fresno - Aug 15, 2026",
    "npi_providers_inserted": npi_inserted,
    "timestamp": datetime.now().isoformat()
}
print(f"CYCLE_COMPLETE|{json.dumps(report)}")