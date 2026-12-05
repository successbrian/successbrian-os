# Fresno Metro Search Patterns (Verified Jul 19, 2026)

## Working NPI Query Pattern
```python
# Verified working with curl + --compressed
params = f"version=2.1&state=CA&city={city.lower()}&taxonomy_description={taxonomy}&limit=200&enumeration_type=NPI-1"
url = f"https://npiregistry.cms.hhs.gov/api/?{params}"

r = subprocess.run(
    ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url],
    capture_output=True, text=True, timeout=30
)
data = json.loads(r.stdout)
```

Cities: fresno, clovis, madera, visalia, tulare, hanford
Taxonomies with highest yield: chiropractor, dietitian, nutritionist, massage therapist

## Non-Working Patterns (Avoid)
- **urllib.request.urlopen** against NPI API — consistently fails with parsing errors
- **Pioneer Press/twincities.com** obituary scraping for Fresno — no Fresno coverage
- **Fresno chamber directory** — JS-rendered, no contact data extractable
- **SearXNG queries for specific Fresno businesses** — 25-60% timeout rate, returns non-local results

## Phone-Based Lead Discovery (When No Emails)
```bash
# Check existing phone-only leads
psql -U successbrian -d ecosystem_central -t -A -c "
SELECT full_name, phone, source 
FROM lead_scraper.oliabo_leads 
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND (email IS NULL OR email = '')
AND phone IS NOT NULL AND phone != '';"
```

## Event-Conflict Safe Search
For Dream Big Fresno (Aug 15, 2026) - no local competition:
- Women's Wellness & Wealth Expo (Atlanta, GA) is same-day but different market
- No Fresno-area competitor events identified on Aug 15, 2026

## Database Query Templates
```sql
-- Fresno metro lead count
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford');

-- Leads with emails (prioritize these)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND email IS NOT NULL AND email != '';

-- High-value targets (wellness occupation + email)
SELECT * FROM lead_scraper.oliabo_leads 
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND email IS NOT NULL 
AND (LOWER(notes) LIKE '%chiropractor%' OR LOWER(notes) LIKE '%nutrition%' OR LOWER(notes) LIKE '%dietitian%');
```