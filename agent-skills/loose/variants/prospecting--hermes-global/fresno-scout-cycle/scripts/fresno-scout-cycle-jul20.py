#!/usr/bin/env python3
"""
Fresno Scout Cycle - Jul 20, 2026 Execution
Discover leads for Dream Big Fresno (Aug 15, 2026)
"""
import subprocess
import json
import time
import urllib.request
import urllib.parse
import re

def pg_query(sql, db='people_unified'):
    """Query PostgreSQL database"""
    r = subprocess.run(['psql', '-U', 'successbrian', '-d', db, '-t', '-A', '-c', sql],
                       capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        return f"ERROR: {r.stderr.strip()[:200]}"
    return r.stdout.strip()

def pg_insert(sql, db='ecosystem_central'):
    """Insert into PostgreSQL database"""
    r = subprocess.run(['psql', '-U', 'successbrian', '-d', db, '-c', sql],
                       capture_output=True, text=True, timeout=15)
    return r.returncode == 0

def curl_text(url):
    """Fetch URL with curl"""
    cmd = ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        return ""
    return r.stdout

def curl_json(url):
    """Fetch JSON from API"""
    cmd = ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except:
        return None

# Fresno metro cities
METRO_CITIES = ['fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford']

# NPI high-yield wellness taxonomies
TAXONOMIES = ["nutritionist", "dietitian", "massage therapist", "acupuncturist"]

providers_inserted = 0

# NPI Discovery - Fresno metro
for city in METRO_CITIES:
    for taxonomy in TAXONOMIES:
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
            safe_city = city.title()
            phone = ""
            for addr in provider.get('addresses', []):
                if addr.get('address_type') == 'LOCATION':
                    phone = addr.get('telephone', '').replace("'", "''")
                    break
            
            sql = f"INSERT INTO lead_scraper.oliabo_leads (location_city, full_name, email, phone, source, notes, status, quality_score) VALUES ('{safe_city}', '{safe_first} {safe_last}', '', '{phone}', 'npi_fresno_metro', 'NPI: {taxonomy}', 'new', 50) ON CONFLICT DO NOTHING;"
            if pg_insert(sql):
                providers_inserted += 1
        
        time.sleep(0.3)

print(f"NPI_DISCOVERY|{providers_inserted}_providers_inserted")

# Check current pipeline state
total_pipeline = pg_query("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';")
print(f"PIPELINE_TOTAL|{total_pipeline}")

# Check ecosystem_central Fresno metro leads
ecosystem_count = pg_query("SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE location_city IN ('Fresno','Clovis','Madera','Visalia','Tulare','Hanford');")
print(f"ECOSYSTEM_METRO|{ecosystem_count}")

# Check wellness leads in people_unified
wellness_count = pg_query("""
    SELECT COUNT(*) FROM people.pipelines pl 
    JOIN people.people p ON pl.person_id = p.id 
    WHERE pl.pipeline = 'oliabo_fresno' 
    AND UPPER(p.state) = 'CA'
    AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%nutrition%' OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%');
""")
print(f"WELLNESS_CA|{wellness_count}")

# Check MLM leads
mlm_count = pg_query("""
    SELECT COUNT(*) FROM people.pipelines pl 
    JOIN people.people p ON pl.person_id = p.id 
    WHERE pl.pipeline = 'oliabo_fresno' 
    AND UPPER(p.state) = 'CA'
    AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%' OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%herbalife%' OR p.occupation ILIKE '%dottera%' OR p.occupation ILIKE '%young living%' OR p.occupation ILIKE '%plexus%');
""")
print(f"MLM_CA|{mlm_count}")

# Check high-score prospects (score >= 70)
high_score = pg_query("SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON pl.person_id = p.id WHERE pl.pipeline = 'oliabo_fresno' AND p.state = 'CA' AND pl.lead_score >= 70;")
print(f"HIGH_SCORE_CA|{high_score}")
