---
name: npi-registry-api
description: "NPI Registry CMS API prospecting for healthcare leads."
version: 1.0.0
author: Oliabo Atlanta Scout
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [Prospecting, NPI, Healthcare, PostgreSQL, Bulk-Insert]
    related_skills: [lead-finding-free-sources, fresno-scout-cycle]
---

# NPI Registry API Prospecting

Use when you need dense, real-person leads for a US metro area and want phone numbers without fighting bot protection. The NPI Registry is a free, open REST API returning every licensed healthcare provider with name, taxonomy, address, and phone.

## When to Use

- Health/wellness event targeting (Dream Big Fresno pattern)
- Building a local provider pipeline (chiropractors, nutritionists, therapists, etc.)
- Phone-based outreach when emails are unavailable
- Supplementing search-engine discovery with authoritative government data

**Prerequisites:**
- Python 3 with `subprocess` (for curl-based NPI queries)
- PostgreSQL `psql` access to `people_unified` database via `memory_writer` role
- Network access to `https://npiregistry.cms.hhs.gov/api/`
- ⚠️ Do NOT use `psycopg2.connect(user='postgres')` — peer auth fails in cron mode. Use `psql` subprocess with `memory_writer` + PGPASSWORD instead.

## Core Workflow (cron-safe)

### 1. Define Target Area

Pick cities within the event territory. For Fresno metro: `fresno`, `clovis`, `madera`, `visalia`, `tulare`, `hanford`.

### 2. Choose Taxonomies

Use provider types that match your audience. Verified working list:

```
chiropractor, nutritionist, dietitian, massage therapist, physician,
physical therapist, acupuncturator, dentist, nurse practitioner,
psychologist, social worker, midwife, occupational therapist,
pharmacist, optometrist
```

**Edge taxonomies (when core taxonomies are saturated):** When the core list returns 0 new leads, probe these edge taxonomies. Verified Aug 21, 2026 — yielded 17 new Fresno metro providers across 84 queries. **Note:** Edge taxonomies continue to yield new leads but with high duplication rates (typically 79.5%+ dup as of Sep 2026). See memory for current saturation levels.

```
community health worker, health educator, preventive medicine,
addiction medicine, sports medicine, rehabilitation counselor,
home health aide, occupational medicine
```


### 3. Query the API

**Endpoint:** `https://npiregistry.cms.hhs.gov/api/`

**Required params:** `version=2.1`, `state=CA`, `city={city}`, `taxonomy_description={tax}`, `limit=200`, `enumeration_type=NPI-1`

**⚠️ Use curl via subprocess, NOT urllib.** The NPI API returns clean JSON to curl but fails with `Expecting value: line 1 column 1` from Python's `urllib.request.urlopen`.

```python
import subprocess, json
from urllib.parse import quote

def curl_npi(city, taxonomy):
    # URL encode the taxonomy parameter
    tax_encoded = quote(taxonomy)
    params = f"version=2.1&state=CA&city={city}&taxonomy_description={tax_encoded}&limit=200&enumeration_type=NPI-1"
    url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
    r = subprocess.run(['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0', url],
                       capture_output=True, timeout=20)
    try:
        data = json.loads(r.stdout)
    except json.JSONDecodeError:
        # API returned non-JSON (empty HTML, error page, etc.)
        return []
    return data.get('results', [])
```

### 4. Extract Fields

```python
for p in results:
    basic = p.get('basic', {})
    first = basic.get('first_name', '')
    last = basic.get('last_name', '')
    
    phone = ''
    city_found = ''
    for addr in p.get('addresses', []):
        if addr.get('address_purpose') == 'LOCATION':   # NOT 'address_type'
            phone = addr.get('telephone_number', '')    # NOT 'telephone'
            city_found = addr.get('city', '')
            break
```

**Pitfall — field names: NPI uses `address_purpose` (not `address_type`) and `telephone_number` (not `telephone`). See `references/npi-field-mapping.md`.

**Pitfall — NPI number is top-level, not in `basic`:** `prov.number` is the top-level NPI, NOT `basic.number`. Using `basic.get("number","")` returns empty, causing false saturation reports during dedup. See `references/npi-field-mapping.md`.

## Pitfall — `count` field is unreliable: The `data.get('count', 0)` field in NPI API v2.1 responses can return 0 even when `results` contains valid providers. Always use `len(data.get('results', []))` to determine if results were returned. Discovered Aug 17, 2026 during Fresno metro NPI discovery cycle (9,769 providers fetched, `count` returned 0 on multiple queries).

### 5. Dedup

Dedup by `(first_name.lower(), last_name.lower(), city.lower())` before insert. A single provider can appear in multiple taxonomy queries for the same city.

### 6. Bulk Insert into people_unified

**Schema:** `people_unified.people` uses `first_name` + `last_name` (not `full_name`), `lead_score` (not `quality_score`), and `occupation` (not `notes`).

**Bulk insert pattern (cron-safe, Aug 21, 2026):** Use `psql` subprocess with `memory_writer` role. Write lead records to a CSV file, then a SQL script with `CREATE TEMP TABLE` → `\copy FROM FILE` → `INSERT ... WHERE NOT EXISTS` → pipeline link → `DROP TABLE`, all executed via `psql -f` in a single session. See `people-unified-pipeline-patterns` for the full template pattern.

```python
import psycopg2
from psycopg2.extras import execute_values

conn = psycopg2.connect(dbname='people_unified', user='postgres')
cur = conn.cursor()

# Temp table for staging
cur.execute("""
CREATE TEMP TABLE _staging_npi (
    first_name text, last_name text, city text, state text,
    phone text, taxonomy text, source text
) ON COMMIT DROP;
""")

# Bulk load via execute_values
records = [(r['first_name'], r['last_name'], r['city'], r['state'],
            r['phone'], r['taxonomy'], r['source']) for r in unique_leads]
execute_values(cur, """
    INSERT INTO _staging_npi (first_name, last_name, city, state, phone, taxonomy, source)
    VALUES %s
""", records)

# Insert new people (skip existing name+city+state)
cur.execute("""
INSERT INTO people.people (first_name, last_name, source, city, state, lead_score, occupation, status)
SELECT first_name, last_name, source, city, state, 40, taxonomy, 'suspect'
FROM _staging_npi s
WHERE NOT EXISTS (
    SELECT 1 FROM people.people p
    WHERE p.first_name = s.first_name
      AND p.last_name = s.last_name
      AND p.city = s.city
      AND p.state = s.state
);
""")

# Link to pipeline (skip existing pipeline links)
cur.execute("""
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state)
SELECT p.id, 'oliabo_atlanta', 'suspect', p.lead_score, p.city, p.state
FROM people.people p
JOIN _staging_npi s ON p.first_name = s.first_name
    AND p.last_name = s.last_name
    AND p.city = s.city
    AND p.state = s.state
WHERE NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_atlanta'
);
""")

conn.commit()
```

**Why psycopg2 over COPY via psql subprocess:** `COPY` from STDIN in a subprocess is fragile with temp tables and CSV quoting. `execute_values` with a temp table is reliable and fast for ~3K records.

### 7. Pipeline Status Constraint

`people.pipelines.status` only accepts: `suspect`, `prospect`, `customer`, `downline`, `upline`, `crossline`, `closed_won`, `closed_lost`, `dormant`, `never_approached`.

Do NOT use `'new'` — it violates the check constraint and fails silently.

## Rate Limiting

- ~1,000 queries/day per IP is safe
- Use 0.3s delay between requests
- For 6 cities × 15 taxonomies = 90 queries, runtime is ~3 minutes

## Verification

```sql
-- Total in pipeline for state
SELECT COUNT(*) FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND p.state = 'CA';

-- City breakdown
SELECT p.city, COUNT(*) FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND p.state = 'CA'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
GROUP BY p.city ORDER BY p.city;

-- Source verification
SELECT p.source, COUNT(*) FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND p.state = 'CA'
GROUP BY p.source ORDER BY COUNT(*) DESC;
```

## Known Limitations

- **Zero emails returned.** NPI provides phone numbers only. These are name+phone leads requiring enrichment.
- **City field comes from LOCATION address**, not the query city. A provider may be tagged with their office city rather than the queried city.
- **No social media or personal emails.** These are institutional providers.

## Cron-Mode Report Delivery

**A2A hub working (verified Aug 20-21, 2026):** The A2A hub at `http://100.118.196.66:18087` is reachable from cron mode via raw-IP HTTP. Use `message/send` with `to`, `from` (agentId string), and `message` (single JSON string) params:

```python
payload = json.dumps({
    "jsonrpc": "2.0", "id": 1,
    "method": "message/send",
    "params": {
        "to": "altair",
        "from": "oliabo-atlanta",
        "message": json.dumps({"summary": "...", "new_leads": 17, ...})
    }
})
r = subprocess.run(['curl', '-s', '-X', 'POST', '-H', 'Content-Type: application/json',
                    '-d', payload, 'http://100.118.196.66:18087/'],
                   capture_output=True, text=True, timeout=15)
# Response: {"jsonrpc":"2.0","result":{"sent":true,"delivery":"queued"}}
```

**Fallback still recommended:** Always also INSERT into `lead_scraper.agent_reports` via `memory_writer` role — it's the persistent record that survives hub outages.

## Cross-City Scout Usage (Nashville scout for Fresno)

When the Nashville scout (`oliabo-nashville`) is offline or not registered for its home territory, it can still be used to discover leads in other cities (e.g., Fresno metro) by inserting leads into its pipeline (`oliabo_nashville`) with the target city's metadata. This pattern was verified during the Nashville search cycle for Dream Big Fresno (Aug 15, 2026), where wellness.com and Meetup.com sources yielded 83 new leads inserted into the `oliabo_nashville` pipeline with city set to Fresno/Clovis/etc. and state=CA.

**Pipeline Linking Example:**
```sql
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, country)
SELECT p.id, 'oliabo_nashville', 'suspect', p.city, p.state, p.country
FROM people.people p
WHERE p.source = 'nashville_search'
  AND p.state = 'CA'
  AND LOWER(p.city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_nashville'
  );
```

## Oliabo-Chicago Usage for Fresno Metro Discovery (Sep 3, 2026)

When the oliabo-chicago scout is used for Fresno metro discovery (targeting CA cities, not IL), the following patterns were verified effective:

**Database Schema Notes for people_unified:**
- Use `first_name` + `last_name` (not `full_name`)
- Use `lead_score` (not `quality_score`)
- `tags` column is text[] array - ideal for storing NPI taxonomy as `{NPI:{taxonomy}}`
- `primary_email` is nullable - expect phone-only leads from NPI
- No `primary_phone` column - phone would go in separate `people.phones` table if used

**Insertion Pattern (Verified Sep 3, 2026):**
```sql
-- Insert person with NPI taxonomy in tags array
INSERT INTO people.people (first_name, last_name, state, city, tags, lead_score)
VALUES ('{first}', '{last}', 'CA', '{city}', '{NPI:{taxonomy}}', 50)
ON CONFLICT DO NOTHING
RETURNING id;

-- Link to oliabo_chicago pipeline with appropriate status
INSERT INTO people.pipelines (person_id, pipeline, status)
VALUES ({person_id}, 'oliabo_chicago', 'never_approached')
ON CONFLICT DO NOTHING;
```

**Key Learnings from Sep 3, 2026 Session:**
- Status must be `'never_approached'` (not `'new'`) due to pipeline status check constraint
- NPI API remains reliable for Fresno metro healthcare discovery despite SearXNG degradation for MLM queries
- Successful test insertion: 345 leads (chiropractor: 147, dietitian: 127, nutritionist: 9, massage therapist: 62)
- A2A hub was unreachable for direct reporting - use `lead_scraper.agent_reports` table via `memory_writer` role as fallback
- Rate limiting: 0.1s delay between requests is safe for NPI API (~1,000 queries/day per IP)

**Verification Query:**
```sql
-- Count oliabo_chicago leads in Fresno metro
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_chicago'
  AND p.state = 'CA'
  AND LOWER(p.city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
  AND p.tags @> ARRAY['NPI:{taxonomy}']::text[];
```

## Reference

See `references/npi-field-mapping.md` for the complete API response schema and verified field names. See `references/aug17-2026-fresno-cycle.md` for the Aug 17, 2026 cycle results. See `references/aug21-edge-npi-discovery.md` for edge taxonomy probing results and the 17 new leads found when core taxonomies were saturated.
