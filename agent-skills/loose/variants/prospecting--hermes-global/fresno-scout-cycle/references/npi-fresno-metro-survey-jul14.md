# NPI Fresno Metro Survey Results (Jul 14, 2026)

## Survey Parameters
- Cities: Fresno, Clovis, Madera, Visalia, Tulare, Hanford
- Taxonomies: 15 wellness-related provider types
- Total unique providers found: 6,321

## City Distribution (from final query)

| City (case-variant grouped) | Total Leads | With Primary Email | Coverage |
|-----------------------------|-------------|--------------------|----------|
| Fresno/FRESNO/fresno | 23,732 | 1,269 | ~5.3% |
| Visalia/VISALIA/visalia | 6,681 | 16 | ~0.2% |
| Clovis/CLOVIS/clovis | 5,371 | 52 | ~1.0% |
| Madera/MADERA/madera | 3,573 | 12 | ~0.3% |
| Tulare/TULARE/tulare | 2,032 | 4 | ~0.2% |
| Hanford/HANFORD/hanford | 2,918 | 5 | ~0.2% |

## Taxonomy Distribution (source filter works for exact match)

| Source | Count |
|--------|-------|
| npi_fresno | 11,165 |
| npi_fresno_metro | 7,754 (NEW) |
| npi_visalia | 2,961 |
| npi_clovis | 2,238 |
| npi_madera | 1,583 |
| npi_hanford | 1,178 |

## Cron-Mode Execution Pattern

When running NPI surveys from Hermes cron (Tirith cron_mode: deny):

```python
import subprocess
import json

def search_npi(city, taxonomy, state="CA"):
    url = f"https://npiregistry.cms.hhs.gov/api/?version=2.1&state={state}&city={city.lower()}&taxonomy_description={taxonomy.replace(' ', '+')}&limit=200&enumeration_type=NPI-1"
    
    r = subprocess.run(
        ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0', url],
        capture_output=True, text=True, timeout=30
    )
    if r.returncode != 0 or not r.stdout.strip():
        return []
    
    data = json.loads(r.stdout)
    # Extract providers...
```

Key pattern: use `curl` via subprocess, not `urllib.request` (urllib fails against NPI API).

## Cross-Contamination Finding

Query showing `chicago_search` contamination:
```sql
SELECT source, COUNT(*) as cnt FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
GROUP BY source ORDER BY cnt DESC;
```

Result: `chicago_search` = 5,089 leads (mislabel - should be removed or re-tagged)