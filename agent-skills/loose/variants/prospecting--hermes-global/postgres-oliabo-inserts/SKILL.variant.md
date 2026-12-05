---
name: postgres-oliabo-inserts
description: "Insert leads into people_unified — schema and constraints."
version: 1.0.0
author: Oliabo Scout Fleet
triggers:
  - "insert leads into people_unified"
  - "people.people INSERT"
  - "people.pipelines INSERT"
  - "PostgreSQL lead insert"
  - "pipeline status constraint"
  - "validate_pipeline_insert"
---

# PostgreSQL Oliabo Inserts

Verified insert patterns for `people_unified` database from Oliabo scout cycles.

## people.people Schema

**Critical column order** — must match exactly in INSERT statements:

```sql
first_name, last_name, source, sources, city, state, country,
whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result,
searxng_date, searxng_result, tags, deceased, birthdate, extra_data,
created_date, last_contact, mlm_companies, status, occupation, smoker, diabetic, weightloss, pain,
interests, last_processed_by, enriched_at, relationship_to_deceased
```

### Common Pitfalls

| Mistake | Error Message | Fix |
|---------|--------------|-----|
| `interests` before `deceased` | `column "interests" is of type text[] but expression is of type boolean` | `interests` is `text[]`, placed AFTER `pain` |
| Missing `last_processed_by` | `INSERT has more expressions than target columns` | Column order: ..., `pain`, `interests`, `last_processed_by`, `enriched_at`, ... |
| Using `full_name` | `column "full_name" does not exist` | Use `first_name` + `last_name` separately |
| `json.dumps()` for SQL strings | `column "Name" does not exist` | Use `str.replace("'", "''")` and single quotes |

**Note:** `people_unified.people` has NO `full_name` column, NO `notes` column, NO `quality_score` column. Use `lead_score` instead of `quality_score`.

## people.pipelines Constraints

### Required Columns (first column is `person_id`)
```sql
INSERT INTO people.pipelines (
    person_id, pipeline, status, date_entered, created_at, updated_at,
    entry_method, lead_score, notes, city, state, country,
    email_id, phone_id, preferred_contact, temperature,
    ready_close, forecast_revenue, forecast_close_date,
    distributor_track, post_zoom_nurture, last_engagement_at
) VALUES (...);
```

### Status Check Constraint
Allowed values: `suspect`, `prospect`, `customer`, `downline`, `upline`, `crossline`, `closed_won`, `closed_lost`, `dormant`, `never_approached`

### Trigger Behavior
`validate_pipeline_insert` fires BEFORE INSERT and **forces** any row with `status IN ('prospect', 'engaged_prospect', 'customer', 'distributor')` to:
- `status := 'suspect'`
- `lead_score := 0`
- `temperature := NULL`
- `ready_close := false`
- `distributor_track := false`
- Logs violation to `oliabo.pipeline_violations`

**Use `'suspect'` for all new discovery inserts** to avoid trigger side effects.

### Temperature Check
`temperature` must be NULL or one of: `cold`, `warm`, `hot`

## Verified Python Pattern

```python
import subprocess, json
from datetime import datetime

def insert_lead(lead):
    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    extra = json.dumps({'taxonomy': lead.get('taxonomy',''), 'phone': lead.get('phone','')}).replace("'", "''")
    
    # people insert
    people_sql = f"""INSERT INTO people.people (
        first_name, last_name, source, sources, city, state, country,
        whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result,
        searxng_date, searxng_result, tags, deceased, birthdate, extra_data,
        created_date, last_contact, mlm_companies, status, occupation, smoker, diabetic, weightloss, pain,
        interests, last_processed_by, enriched_at, relationship_to_deceased
    ) VALUES (
        '{lead["first_name"].replace("'", "''")}', '{lead["last_name"].replace("'", "''")}',
        'atlanta_search', ARRAY['atlanta_search'], '{lead.get("city","Fresno")}', 'CA', 'US',
        NULL, '{lead.get("email","")}', {lead.get("lead_score",40)},
        NULL, NULL, NULL, NULL, NULL, NULL,
        ARRAY[]::text[], false, NULL, '{extra}'::jsonb,
        '{now}', NULL, ARRAY[]::text[], NULL, '{lead.get("taxonomy","")}',
        NULL, NULL, NULL, NULL,
        ARRAY[]::text[], NULL, NULL, NULL
    ) ON CONFLICT DO NOTHING;"""
    
    r = subprocess.run(["psql", "-U", "successbrian", "-d", "people_unified", "-c", people_sql],
                       capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        return False
    
    # Get person_id
    id_sql = f"""SELECT id FROM people.people WHERE first_name = '{lead["first_name"].replace("'", "''")}'
                 AND last_name = '{lead["last_name"].replace("'", "''")}'
                 AND city = '{lead.get("city","Fresno")}' AND source = 'atlanta_search'
                 ORDER BY id DESC LIMIT 1"""
    id_out = subprocess.run(["psql", "-U", "successbrian", "-d", "people_unified", "-t", "-A", "-c", id_sql],
                            capture_output=True, text=True, timeout=15).stdout.strip()
    if not id_out or not id_out.isdigit():
        return False
    
    pid = int(id_out)
    pipe_sql = f"""INSERT INTO people.pipelines (
        person_id, pipeline, status, date_entered, created_at, updated_at,
        entry_method, lead_score, notes, city, state, country,
        email_id, phone_id, preferred_contact, temperature,
        ready_close, forecast_revenue, forecast_close_date,
        distributor_track, post_zoom_nurture, last_engagement_at
    ) VALUES (
        {pid}, 'oliabo_atlanta', 'suspect', '{now}', '{now}', '{now}',
        'web_discovery', {lead.get("lead_score",40)}, 'atlanta_search {lead.get("city","Fresno")}',
        '{lead.get("city","Fresno")}', 'CA', 'US',
        NULL, NULL, NULL, NULL,
        false, NULL, NULL, false, false, NULL
    ) ON CONFLICT DO NOTHING;"""
    
    r = subprocess.run(["psql", "-U", "successbrian", "-d", "people_unified", "-c", pipe_sql],
                       capture_output=True, text=True, timeout=30)
    return r.returncode == 0
```

## Batch Insert Pattern for Bulk NPI Data

When inserting thousands of NPI-discovered leads, row-by-row INSERTs are too slow. Use a temp table + `\copy` + batch INSERT pattern.

### Step 1: Create temp table and bulk-load candidates

```python
import subprocess

# Create temp table matching lead schema
subprocess.run(["psql", "-U", "successbrian", "-d", "people_unified", "-c",
    "CREATE TEMP TABLE _npi_leads (first_name text, last_name text, city text, state text, phone text, occupation text, source text, lead_score smallint) ON COMMIT DROP;"],
    capture_output=True, timeout=15)

# Bulk load via copy from stdin
copy_lines = []
for lead in all_leads:
    copy_lines.append(f"{lead['first']}\t{lead['last']}\t{lead['city']}\t{lead['state']}\t{lead['phone']}\t{lead['occupation']}\t{lead['source']}\t{lead['score']}")
copy_data = "\n".join(copy_lines)

p = subprocess.Popen(
    ["psql", "-U", "successbrian", "-d", "people_unified", "-c", "\\copy _npi_leads FROM STDIN;"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
p.communicate(input=copy_data.encode(), timeout=60)
```

### Step 2: Batch INSERT new people, excluding existing pipeline matches

```sql
INSERT INTO people.people (first_name, last_name, source, city, state, lead_score, occupation, status)
SELECT n.first_name, n.last_name, n.source, n.city, n.state, n.lead_score, n.occupation, 'suspect'
FROM _npi_leads n
LEFT JOIN people.pipelines pl ON pl.pipeline = 'oliabo_atlanta'
    AND pl.person_id IN (
        SELECT p.id FROM people.people p
        WHERE p.first_name = n.first_name
          AND p.last_name = n.last_name
          AND LOWER(p.city) = LOWER(n.city)
    )
WHERE pl.person_id IS NULL
ON CONFLICT DO NOTHING
RETURNING id, first_name, last_name, city, state;
```

### Step 3: Batch INSERT phones and pipeline links

```sql
-- Phones
INSERT INTO people.phones (person_id, phone, phone_type, source)
SELECT p.id, n.phone, 'location', 'npi'
FROM _npi_leads n
JOIN people.people p ON p.first_name = n.first_name
    AND p.last_name = n.last_name
    AND LOWER(p.city) = LOWER(n.city)
    AND p.source = 'atlanta_search'
WHERE n.phone IS NOT NULL AND n.phone != ''
ON CONFLICT DO NOTHING;

-- Pipelines
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state)
SELECT p.id, 'oliabo_atlanta', 'suspect', p.lead_score, p.city, p.state
FROM people.people p
WHERE p.source = 'atlanta_search'
  AND p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_atlanta')
ON CONFLICT DO NOTHING;
```

### Why this pattern

- **Temp table + COPY** loads 4,000+ candidates in seconds, avoiding shell arg limits
- **LEFT JOIN dedup** in SQL is far faster than per-row Python dedup checks
- **Single RETURNING** gives you all inserted IDs for downstream phone/pipeline inserts
- **ON CONFLICT DO NOTHING** handles race conditions from concurrent cycles

### Parallel NPI Discovery (ThreadPoolExecutor)

For querying NPI across many city+taxonomy combinations:

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def npi_city_tax(city, tax):
    url = f"https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city={city}&taxonomy_description={tax}&limit=200&enumeration_type=NPI-1"
    r = subprocess.run(['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0', url],
        capture_output=True, text=True, timeout=20)
    data = json.loads(r.stdout)
    # ... parse results into lead dicts ...
    return leads

with ThreadPoolExecutor(max_workers=4) as executor:
    futures = {}
    for city in CITIES:
        for tax in TAXONOMIES:
            fut = executor.submit(npi_city_tax, city, tax)
            futures[fut] = (city, tax)
    for fut in as_completed(futures):
        city, tax = futures[fut]
        leads = fut.result()
        all_leads.extend(leads)
```

**Note:** Some NPI taxonomy queries return empty or error responses (`Expecting value: line 1 column 1`). Wrap each query in try/except and log failures — do not let one bad query abort the whole cycle.

## Cross-City Scout Insert Pattern (Aug 2026)

When a non-primary scout discovers leads for another city's event, use that scout's own pipeline with the target city's metadata:

```python
# Nashville scout inserting Fresno leads
SOURCE = 'nashville_search'
PIPELINE = 'oliabo_nashville'
STATE = 'CA'

sql_people = f"""INSERT INTO people.people 
    (first_name, last_name, source, city, state, lead_score, occupation, status) 
    VALUES ('{safe_first}', '{safe_last}', '{SOURCE}', '{safe_city}', '{STATE}', {lead_score}, '{safe_occ}', 'suspect')
    ON CONFLICT DO NOTHING"""

sql_pipeline = f"""INSERT INTO people.pipelines 
    (person_id, pipeline, status, lead_score, city, state) 
    VALUES ({person_id}, '{PIPELINE}', 'suspect', {lead_score}, '{safe_city}', '{STATE}')
    ON CONFLICT DO NOTHING"""
```

**Verified (Aug 14, 2026):** 888 new leads inserted via this pattern. Pipeline grew from 132,102 to 132,990 CA leads.

## Pipeline Link-Only Pattern (No New People Insert)

When records already exist in `people.people` but are not linked to the target pipeline, use a single INSERT ... SELECT to link them without re-inserting people:

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state)
SELECT p.id, 'oliabo_atlanta', 'suspect', p.lead_score, p.city, p.state
FROM people.people p
WHERE p.source = 'atlanta_search'
  AND LOWER(p.state) = 'ca'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_atlanta')
ON CONFLICT DO NOTHING;
```

**Verified (Aug 15, 2026):** Linked 1,679 existing `atlanta_search` records to `oliabo_atlanta` pipeline in one query.

## Key Rules
- Always use `'suspect'` for new pipeline inserts (trigger will reject `'prospect'`)
- Always include `person_id` as the first column in pipelines INSERT
- `interests` is `text[]` — use `ARRAY[]::text[]` for empty, not `false`
- Use single quotes for SQL strings, never `json.dumps()` for SQL values
- `ON CONFLICT DO NOTHING` on both tables to handle race conditions
- `primary_email` is nullable — expect phone-only leads from NPI discovery
- For bulk inserts (>500 leads), use temp table + COPY pattern instead of row-by-row
