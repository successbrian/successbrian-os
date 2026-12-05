# Search Engine Fallback Pattern (Cron Mode)

When DuckDuckGo and SearXNG fail in cron mode, use reliable alternatives:

## Primary Fallback: NPI Registry API

Healthcare providers with names, specialties, addresses, and phones. No auth required.

```python
import subprocess, json

def search_npi(city, taxonomy):
    params = f"version=2.1&state=CA&city={city.lower()}&taxonomy_description={taxonomy.replace(' ', '+')}&limit=200&enumeration_type=NPI-1"
    url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
    
    r = subprocess.run(
        ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url],
        capture_output=True, text=True, timeout=30
    )
    data = json.loads(r.stdout)
    # Extract: first_name, last_name, credential, specialty, phone, address
```

### ⚠️ Critical Limitation: No Email Addresses

NPI Registry returns **NO email addresses** - only names, phones, and addresses. This means:
- All NPI-sourced leads are phone-only
- Requires enrichment via Meghan's people-scout pipeline for email discovery
- Target chiropractors and nutritionists for highest MLM crossover potential

## Secondary Fallback: Church Staff Directories

Simple HTML, real person emails. Search: `"site:*.org staff directory [city] CA"` or `"site:*.church staff [city]"`

- Look for `/leaders-and-team` or `/our-staff` paths
- Extract from anchor tags: `>([A-Z][a-z]+ [A-Z][a-z]+)</a>`

## Tertiary Fallback: Legacy.com Echovita Sitemaps

Public XML sitemaps with ~2,500 US obituaries. Names extracted from URL paths.

## Cron-Mode Pattern

Always route through `/tmp/*.py` file execution, not inline code:
```python
# Write script to /tmp/
write_file(content=script_content, path='/tmp/npi_query.py')
# Execute
terminal('python3 /tmp/npi_query.py')
```

See `a2a-communication:references/a2a-hub-cron-working-pattern-jul15.md` for the general Hermes cron-mode workaround pattern.