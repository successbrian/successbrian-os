#!/usr/bin/env python3
"""
NPI Registry Discovery Script - Fresno Metro (Optimized for Cron Mode)
Updated Jul 20, 2026 - targets high-yield wellness taxonomies to avoid timeout
Yields: ~300-400 providers for Fresno metro (batch mode)
"""
import subprocess
import json
import time

def curl_json(url):
    """Fetch JSON from NPI API with proper headers"""
    cmd = ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except:
        return None

def pg_insert(sql):
    """Insert into ecosystem_central lead_scraper.oliabo_leads"""
    r = subprocess.run(['psql', '-U', 'successbrian', '-d', 'ecosystem_central', '-c', sql],
                       capture_output=True, text=True, timeout=30)
    return r.returncode == 0

def get_phone(provider):
    """Extract phone from NPI API response - uses address_purpose NOT address_type, telephone_number NOT telephone"""
    for addr in provider.get('addresses', []):
        if addr.get('address_purpose') == 'LOCATION':
            return addr.get('telephone_number', '')
    return ''

# Configuration: Reduced to high-yield wellness taxonomies to avoid timeout
# Full 14-taxonomy run times out at 300s - split into batches
CITIES = ["fresno", "clovis", "madera", "visalia", "tulare", "hanford"]
TAXONOMIES_HIGH_YIELD = [
    "nutritionist", "dietitian", "massage therapist", "acupuncturist"
]  # Focus on these for phone-based outreach

providers_inserted = 0

for city in CITIES:
    for taxonomy in TAXONOMIES_HIGH_YIELD:
        params = f"version=2.1&state=CA&city={city}&taxonomy_description={taxonomy}&limit=200&enumeration_type=NPI-1"
        url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
        
        data = curl_json(url)
        if not data:
            continue
            
        for provider in data.get("results", []):
            basic = provider.get("basic", {})
            first = basic.get("first_name", "")
            last = basic.get("last_name", "")
            if not first or not last:
                continue
            
            safe_first = first.replace("'", "''")
            safe_last = last.replace("'", "''")
            safe_city = city.title().replace("'", "''")
            phone = get_phone(provider).replace("'", "''")
            
            sql = f"INSERT INTO lead_scraper.oliabo_leads (city, full_name, email, phone, source, notes, status, quality_score) VALUES ('{safe_city}', '{safe_first} {safe_last}', '', '{phone}', 'npi_fresno_metro', 'NPI: {taxonomy}', 'new', 50) ON CONFLICT DO NOTHING;"
            if pg_insert(sql):
                providers_inserted += 1
        
        time.sleep(0.3)  # Avoid rate limiting

print(f"NPI_DISCOVERY_COMPLETE|{providers_inserted}_providers_inserted")