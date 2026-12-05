#!/usr/bin/env python3
"""
NPI Saturation Spot-Check Script
Fast verification that NPI Registry API is saturated for a metro area.
Run time: ~2 minutes vs 10+ minutes for full crawl.

Usage: python3 npi_saturation_check.py
"""
import subprocess, json, time, urllib.parse, os, sys

# ---- Config ----
NPI_API = "https://npiregistry.cms.hhs.gov/api/"
STATE = "CA"
CITIES = ["fresno", "clovis", "madera"]  # Top 3 cities by volume
TAXONOMIES = ["chiropractor", "nutritionist", "massage therapist"]  # Top 3 by volume
LIMIT = 200

def pg(sql, timeout=30):
    """Execute SQL on people_unified via Unix socket."""
    r = subprocess.run(
        ["psql", "-h", "/var/run/postgresql", "-U", "successbrian", "-d", "people_unified",
         "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=timeout)
    return r.stdout.strip() if r.returncode == 0 else f"ERROR: {r.stderr.strip()[:300]}"

def fetch_npi(city, tax):
    """Fetch NPI providers for city+taxonomy."""
    tax_enc = urllib.parse.quote(tax)
    url = f"{NPI_API}?version=2.1&state={STATE}&city={city}&taxonomy_description={tax_enc}&limit={LIMIT}&enumeration_type=NPI-1"
    r = subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", url],
                       capture_output=True, text=True, timeout=15)
    raw = r.stdout
    if not raw or not raw.strip().startswith('{'):
        return []
    try:
        return json.loads(raw).get("results", [])
    except:
        return []

def check_exists(first, last, cities=None):
    """Check if name exists in people_unified for given cities."""
    if cities is None:
        cities = ["fresno", "clovis", "madera", "visalia", "tulare", "hanford"]
    city_list = ", ".join(f"'{c}'" for c in cities)
    safe_first = first.replace("'", "''")
    safe_last = last.replace("'", "''")
    sql = f"SELECT COUNT(*) FROM people.people WHERE LOWER(first_name)='{safe_first.lower()}' AND LOWER(last_name)='{safe_last.lower()}' AND state='{STATE}' AND LOWER(city) IN ({city_list}) LIMIT 1;"
    result = pg(sql)
    try:
        return int(result or 0) > 0
    except:
        return False

def main():
    print("=" * 60)
    print("NPI SATURATION SPOT-CHECK")
    print(f"State: {STATE}")
    print(f"Cities: {CITIES}")
    print(f"Taxonomies: {TAXONOMIES}")
    print("=" * 60)
    
    tested = existing = new = 0
    
    for city in CITIES:
        for tax in TAXONOMIES:
            print(f"\n  {city} + {tax}...")
            results = fetch_npi(city, tax)
            print(f"    Fetched: {len(results)} providers")
            
            for prov in results:
                npi = str(prov.get("number", ""))
                basic = prov.get("basic", {}) or {}
                first = (basic.get("first_name") or "").strip()
                last = (basic.get("last_name") or "").strip()
                
                if not first or not last or not npi:
                    continue
                
                tested += 1
                if check_exists(first, last):
                    existing += 1
                else:
                    new += 1
            
            time.sleep(0.15)
    
    print("\n" + "=" * 60)
    print(f"RESULTS:")
    print(f"  Tested:   {tested}")
    print(f"  Existing: {existing}")
    print(f"  New:      {new}")
    saturation = 100 * existing / max(1, tested)
    print(f"  Saturation: {saturation:.1f}%")
    print("=" * 60)
    
    if saturation >= 99.0:
        print("✅ PIPELINE SATURATED — Skip full NPI crawl")
        return 0
    else:
        print("⚠️  NOT SATURATED — Full crawl may yield new leads")
        return 1

if __name__ == "__main__":
    sys.exit(main())