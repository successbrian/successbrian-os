# NPI Registry API — Free US Healthcare Provider Leads

**Source type:** Free government API (no auth required)
**Success rate:** VERY HIGH — 2,000+ providers per metro area in ~3 minutes
**Best for:** Chiropractors, nutritionists, dietitians, massage therapists, physicians, PTs, acupuncturists
**Limitation:** Zero emails returned — name + phone + specialty only. Requires enrichment downstream.

## API Endpoint

```
https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=fresno&taxonomy_description=chiropractor&limit=200&enumeration_type=NPI-1
```

## Parameters

| Param | Example | Notes |
|-------|---------|-------|
| `version` | `2.1` | Required |
| `state` | `CA` | 2-letter state code |
| `city` | `fresno` | Lowercase city name |
| `taxonomy_description` | `chiropractor` | Provider type (see list below) |
| `limit` | `200` | Max results per page |
| `enumeration_type` | `NPI-1` | Individual providers only (not orgs) |

## Working Taxonomies

`chiropractor`, `nutritionist`, `dietitian`, `massage therapist`, `physical therapist`, `acupuncturist`, `physician`, `nurse practitioner`, `licensed practical nurse`, `registered nurse`, `occupational therapist`, `psychologist`, `social worker`, `midwife`, `pharmacist`, `optometrist`, `dentist`

## Response Fields

- `basic.first_name`, `basic.last_name` — provider name
- `addresses[].telephone_number` — phone (filter `address_purpose == 'LOCATION'`)
- `taxonomies[].desc` — specialty (use primary taxonomy)
- `basic.npi` — unique NPI number (good dedup key)

## Critical Pitfalls

1. **Use curl, not urllib** — Python `urllib.request.urlopen` fails with JSON parse error against this API. Use `subprocess.run(['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0', url])`.
2. **Phone field name is `telephone_number`** in the `addresses` array, NOT `telephone`. Filter by `address_purpose == 'LOCATION'`.
3. **Rate limit:** ~1,000 queries/day per IP. Use 0.5s delay between requests.
4. **No emails returned** — NPI is a licensing database, not a contact directory. These are phone-only leads needing enrichment.
5. **Multi-word taxonomies need URL encoding** — `massage therapist` → `taxonomy_description=massage%20therapist` or use `urllib.parse.quote()`.

## Discovery Pattern (Cron-Safe)

```python
import subprocess, json, time, urllib.parse

def fetch_npi(city, taxonomy):
    params = f"version=2.1&state=CA&city={urllib.parse.quote(city)}&taxonomy_description={urllib.parse.quote(taxonomy)}&limit=200&enumeration_type=NPI-1"
    url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
    r = subprocess.run(['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0', url],
                       capture_output=True, text=True, timeout=30)
    data = json.loads(r.stdout)
    return data.get('results', [])

cities = ['fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford']
taxonomies = ['chiropractor', 'nutritionist', 'dietitian']
seen = set()
for city in cities:
    for tax in taxonomies:
        results = fetch_npi(city, tax)
        for p in results:
            name = (p['basic']['first_name'], p['basic']['last_name'])
            if name not in seen:
                seen.add(name)
                # extract phone, taxonomy, insert to DB
        time.sleep(0.5)
```

## Dedup Strategy

- **Name dedup:** `(first_name.lower(), last_name.lower())` — fast, catches most duplicates
- **NPI dedup:** `basic.npi` is a stable unique identifier if storing in a staging table
- **Pipeline dedup:** Check existing `people_unified.people` or `lead_scraper.oliabo_leads` before insert

## Metro Crawl Yield (Fresno, Jul 20 2026 baseline)

| City | Chiropractors | Nutritionists | Dietitians | Total |
|------|---------------|---------------|------------|-------|
| Fresno | 200 | 10 | 133 | 343 |
| Clovis | 40 | 5 | 51 | 96 |
| Madera | 12 | 1 | 14 | 27 |
| Visalia | 43 | 3 | 21 | 67 |
| Tulare | 12 | 0 | 2 | 14 |
| Hanford | 18 | 6 | 33 | 57 |

## Storage Pattern

Insert to `people_unified.people` with:
- `first_name`, `last_name` (split, NOT `full_name`)
- `city`, `state`
- `lead_score = 40` (real people, no email yet)
- `source = 'npi_fresno_metro'` or similar
- `occupation = taxonomy`
- `status = 'suspect'` (people_unified pipelines constraint)

Then link to pipeline via `people.pipelines` with valid status (`prospect` or `suspect`).

For `ecosystem_central.lead_scraper.oliabo_leads`, use `full_name`, `source`, `quality_score`, `status='new'`.

## When to Use

- Primary source for healthcare/wellness professional leads in any US metro
- Best paired with phone-to-email enrichment (Meghan's people-scout, Vera, or directory scraping)
- Do NOT use as sole source — zero email coverage limits outreach to phone/call campaigns

## Saturation Pattern

NPI can be fully exhausted for a mature metro pipeline. After ~10K+ leads are loaded for a target area, additional NPI queries will return providers already present in `people_unified.people` or `ecosystem_central.lead_scraper.oliabo_leads`. Dedup by name will yield 0 new leads. This is not a bug — it means the metro's licensed-provider universe is already captured.

**Saturation indicators:**
- `SELECT COUNT(*)` against target pipeline returns high count (e.g. 10K+)
- NPI queries return results but dedup count = 0
- No new inserts after exhaustive city × taxonomy sweep

When saturated, pivot to:
- Enrichment of existing phone-only leads (email discovery)
- Adjacent verticals not covered by NPI (gym owners, yoga studios, church staff)
- Different metro/region if event scope allows
