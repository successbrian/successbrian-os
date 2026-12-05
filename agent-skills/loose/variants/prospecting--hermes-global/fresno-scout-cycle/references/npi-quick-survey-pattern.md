# NPI Quick Survey Pattern (Jul 14, 2026)

## When to Use
When running cron-mode cycles where full NPI metro sweep (>10 minutes) times out. Use targeted survey on 4-5 highest-value wellness taxonomies instead.

## Pattern
```python
#!/usr/bin/env python3
import subprocess
import json
import time

CITY = "fresno"
TAXONOMIES = ["massage therapist", "acupuncturist", "nutritionist", "chiropractor"]
SOURCE = "fresno_search_npi_quick"
SCORE = 40

def search_npi(city, taxonomy):
    params = f"version=2.1&state=CA&city={city.lower()}&taxonomy_description={taxonomy.replace(' ', '+')}&limit=100&enumeration_type=NPI-1"
    url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
    
    r = subprocess.run(['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0', url],
                       capture_output=True, text=True, timeout=15)
    if r.returncode != 0 or not r.stdout.strip():
        return [], 0
    
    data = json.loads(r.stdout)
    # ... extract providers ...
    return providers, total

for tax in TAXONOMIES:
    providers, count = search_npi(CITY, tax)
    time.sleep(0.3)  # Rate limit
    for p in providers:
        # Insert via psql with proper escaping
        sql = f"INSERT INTO people.people ... ON CONFLICT DO NOTHING"
```

## Key Findings (Jul 14, 2026)
- Massage therapist: 60 found in Fresno
- Acupuncturist: 26 found  
- Nutritionist: 9 found
- Chiropractor: 100 found
- **Total: 195 quick-survey leads**

## Follow-Up
After targeted survey, extend to full 15-taxonomy sweep across all 6 metro cities when time permits. Use background process pattern to avoid command timeout.