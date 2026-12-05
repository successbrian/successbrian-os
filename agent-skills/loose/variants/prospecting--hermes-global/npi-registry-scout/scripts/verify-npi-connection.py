#!/usr/bin/env python3
"""Quick connectivity and rate-limit probe for NPI Registry API."""
import subprocess
import json
import time

def test_npi_connection():
    url = "https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=fresno&taxonomy_description=chiropractor&limit=5&enumeration_type=NPI-1"
    
    start = time.time()
    r = subprocess.run(
        ["curl", "-sL", "--compressed", "-A", "Mozilla/5.0", url],
        capture_output=True, text=True, timeout=30
    )
    elapsed = time.time() - start
    
    if r.returncode != 0:
        print(f"FAIL: curl exit code {r.returncode}")
        print(r.stderr[:500])
        return False
    
    try:
        data = json.loads(r.stdout)
        count = len(data.get("results", []))
        print(f"OK: {count} results in {elapsed:.1f}s")
        
        if count > 0:
            basic = data["results"][0].get("basic", {})
            print(f"Sample: {basic.get('first_name')} {basic.get('last_name')}")
            
            # Check address fields
            addrs = data["results"][0].get("addresses", [])
            for addr in addrs:
                print(f"  {addr.get('address_purpose')}: {addr.get('city')} | phone: {addr.get('telephone_number')}")
        
        return True
    except json.JSONDecodeError as e:
        print(f"FAIL: JSON decode error — {e}")
        print(r.stdout[:200])
        return False

if __name__ == "__main__":
    success = test_npi_connection()
    exit(0 if success else 1)
