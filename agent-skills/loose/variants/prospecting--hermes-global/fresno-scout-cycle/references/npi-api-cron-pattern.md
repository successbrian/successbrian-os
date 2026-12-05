# NPI API Query Pattern for Cron Mode (Jul 20, 2026)

## Pattern: File-based Python Script for NPI Discovery

When web search is unavailable in cron mode, NPI Registry API is a reliable fallback for discovering healthcare providers in Fresno metro.

## Working Approach

```python
import subprocess
import json

cities = ['fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford']
taxonomies = ['chiropractor', 'nutritionist', 'dietitian']

for city in cities:
    for tax in taxonomies:
        url = f"https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city={city}&taxonomy_description={tax}&limit=200"
        cmd = ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0', url]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        data = json.loads(result.stdout)
        count = data.get('result_count', 0)
        # Process and store
```

## Jul 20, 2026 Results

| City | Chiropractors | Nutritionists | Dietitians | Total |
|------|---------------|---------------|------------|-------|
| fresno | 200 | 10 | 133 | 343 |
| clovis | 40 | 5 | 51 | 96 |
| madera | 12 | 1 | 14 | 27 |
| visalia | 43 | 3 | 21 | 67 |
| tulare | 12 | 0 | 2 | 14 |
| hanford | 18 | 6 | 33 | 57 |
| **Total** | **325** | **25** | **254** | **604** |

## Key Insight

NPI API returns 0 emails (providers only) - leads require enrichment via Meghan's people-scout pipeline. However, the name/city/specialty data is 100% clean for the Fresno metro target area.

## Related

See `scripts/npi-fresno-discovery.py` for full implementation.