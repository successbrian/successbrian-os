# Aug 22, 2026 — NPI Saturation Analysis (4 Discovery Cycles)

## Overview
Date: Aug 22, 2026 | Agent: oliabo-nashville | Pipeline: oliabo_nashville | Event: Dream Big Fresno (Aug 15, 2026)

Four NPI discovery cycles executed with diminishing returns, confirming NPI API saturation for the Fresno metro area. 931 orphaned leads linked to pipeline.

## Cycle Architecture

| Cycle | Taxonomies | Cities | API Calls | New Leads | Dup Rate | Orphaned |
|-------|-----------|--------|-----------|-----------|----------|----------|
| 1 | 24 edge | 6 primary | ~288 | **141** | 19% | **402** |
| 2 | 25 broad medical | 6 primary | ~300 | **681** | 63% | 0 |
| 3 | 13 productive | 24 (75-mi radius) | ~312 | **31** | 96% | **529** |
| 4 | 10 specialty subspecialties | 24 (75-mi) | ~480 | **0** | 100% | 0 |

**Saturation signal:** 100% dup rate across 109 queries in Cycle 4 = NPI API fully saturated.

## Extended Radius Cities (24 total)
fresno, clovis, madera, visalia, tulare, hanford, orange cove, lemoore, coalinga, sanger, corcoran, chowchilla, porterville, exeter, dinuba, woodlake, kerman, lindsay, parlier, fowler, kingsburg, selma, farmersville, cutler

## Corrected SQL Pattern (CTE with RETURNING)

```sql
BEGIN;
CREATE UNLOGGED TABLE _npi_fresno_staging (...);
INSERT INTO _npi_fresno_staging VALUES (...);

CREATE UNLOGGED TABLE _existing_npis (npi text PRIMARY KEY);
INSERT INTO _existing_npis SELECT DISTINCT extra_data->>'npi'
FROM people.people WHERE extra_data ? 'npi' AND state = 'CA'
  AND LOWER(city) IN ('fresno','clovis',...,'cutler');

CREATE UNLOGGED TABLE _new_inserts (person_id bigint, npi_num text);

WITH ins AS (
    INSERT INTO people.people (...)
    SELECT ... FROM _npi_fresno_staging s
    WHERE s.npi_num NOT IN (SELECT npi FROM _existing_npis)
      AND (LOWER(s.first_name), LOWER(s.last_name), LOWER(s.city)) NOT IN (
          SELECT LOWER(first_name), LOWER(last_name), LOWER(city)
          FROM people.people WHERE source = 'nashville_search' AND state = 'CA')
    RETURNING id, extra_data->>'npi' AS npi_num
)
INSERT INTO _new_inserts (person_id, npi_num) SELECT id, npi_num FROM ins;

INSERT INTO people.pipelines (...) SELECT ... FROM people.people p JOIN _new_inserts ni ON ...;
INSERT INTO people.phones (...) SELECT ... FROM people.people p JOIN _new_inserts ni ON ... JOIN _npi_fresno_staging s ON ...;

DROP TABLE ...; COMMIT;
```

## Python Pitfalls Encountered

### 1. F-string backslash (Python 3.11)
```python
# BAD — SyntaxError: f-string expression part cannot include a backslash
print(f"Pipeline: {pg_query(f\"SELECT COUNT(*)...\")}")
# GOOD — extract to variable
count = pg_query("SELECT COUNT(*)...")
print(f"Pipeline: {count}")
```

### 2. None handling in dict access
```python
# BAD — AttributeError: 'NoneType' object has no attribute 'replace'
occ = c['occupation'].replace("'", "''")[:200]
# GOOD
occ = (c.get('occupation') or "Unknown").replace("'", "''")[:200]
```
Root cause: `taxonomies[0].get("desc", "Unknown")` returns None when key exists with None value. Use `.get("desc") or "Unknown"`.

### 3. A2A message/poll return shape
```python
poll_result = poll_resp.get("result", [])
msgs = poll_result if isinstance(poll_result, list) else poll_result.get("messages", [])
```

## Validated Script Template

```python
#!/usr/bin/env python3
"""Fresno NPI Discovery Cycle — corrected template"""
import subprocess, json, time, urllib.parse, os, re

AGENT = "oliabo-nashville"
DB_PUB = "people_unified"
DB_REP = "ecosystem_central"
SOURCE = "nashville_search"
PIPELINE = "oliabo_nashville"
STATE = "CA"
HUB_URL = "http://100.118.196.66:18087/"
ORCH = "altair"
REPORTS_USER = "memory_writer"
REPORTS_PW = "Mem0ry_Wr1t3!2026"

RADIUS_CITIES = [
    'fresno','clovis','madera','visalia','tulare','hanford',
    'orange cove','lemoore','coalinga','sanger','corcoran',
    'chowchilla','porterville','exeter','dinuba','woodlake',
    'kerman','lindsay','parlier','fowler','kingsburg','selma',
    'farmersville','cutler',
]
EDGE_TAXS = [
    "Anesthesiology","Radiology","Ophthalmology","Neurology",
    "Dermatology","Hematology","Gastroenterology","Urology",
    "Vascular Surgery","Plastic Surgery","Pathology",
]
NAME_RE = re.compile(r'^[A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)+$')
city_set = set(RADIUS_CITIES)
city_list_sql = ",".join(f"'{c}'" for c in RADIUS_CITIES)

def pg_query(sql, timeout=60, env=None):
    e = env if env else os.environ.copy()
    cmd = ["psql","-h","127.0.0.1","-p","5432","-U","successbrian","-d",DB_PUB,"-t","-A","-c",sql]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=e)
    if r.returncode != 0: return f"ERROR: {r.stderr.strip()[:300]}"
    return r.stdout.strip()

def fetch_npi(city, tax, skip=0, limit=200):
    tax_enc = urllib.parse.quote(tax)
    url = f"https://npiregistry.cms.hhs.gov/api/?version=2.1&state={STATE}&city={city}"
    url += f"&taxonomy_description={tax_enc}&limit={limit}&skip={skip}&enumeration_type=NPI-1"
    r = subprocess.run(["curl","-s","--compressed","-A","Mozilla/5.0",url],
        capture_output=True, text=True, timeout=15)
    if r.returncode != 0 or not r.stdout or r.stdout[0] != '{': return []
    try: data = json.loads(r.stdout)
    except json.JSONDecodeError: return []
    if data.get("Errors"): return []
    return data.get("results", [])

def extract_provider(prov):
    basic = prov.get("basic", {}) or {}
    first = (basic.get("first_name") or "").strip()
    last = (basic.get("last_name") or "").strip()
    if not first or not last: return None
    if not NAME_RE.match(f"{first} {last}"): return None
    first_tc = first.title() if first.isupper() else first
    last_tc = last.title() if last.isupper() else last
    taxonomies = prov.get("taxonomies", [])
    occ = (taxonomies[0].get("desc") if taxonomies and isinstance(taxonomies[0], dict) else None) or "Unknown"
    npi_num = prov.get("number") or ""
    phone = city_found = ""
    for addr in prov.get("addresses", []):
        if addr.get("address_purpose") == "LOCATION":
            phone = addr.get("telephone_number") or ""
            city_found = addr.get("city") or ""
            break
    return {"first": first_tc, "last": last_tc, "npi": npi_num,
            "phone": phone, "occupation": occ, "city": city_found.strip()}

def send_report(report, summary, agent=AGENT, orch=ORCH, hub_url=HUB_URL):
    pipeline_total = pg_query(f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{PIPELINE}';")
    summary += f" Pipeline: {pipeline_total}"
    details_json = json.dumps(report, default=str).replace("'", "''")
    summary_safe = summary.replace("'", "''")
    env = os.environ.copy()
    env['PGPASSWORD'] = REPORTS_PW
    sql = f"INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary, details) VALUES ('{agent}', 'fresno_search_cycle', '{summary_safe}', '{details_json}'::jsonb);"
    subprocess.run(["psql","-h","127.0.0.1","-U",REPORTS_USER,"-d",DB_REP,"-c",sql],
        capture_output=True, text=True, timeout=15, env=env)
    msg_payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "message/send",
        "params": {"to": orch, "from": agent, "message": json.dumps(report)}})
    subprocess.run(["curl","-s","-X","POST","-H","Content-Type: application/json",
        "-d",msg_payload,hub_url], capture_output=True, text=True, timeout=15)
```

## Taxonomy Catalog (62 tried, 39 productive)

### Broad Medical Categories (Cycle 2 — 17 productive, 681 new)
Anesthesiology (166), Radiology (135), Ophthalmology (66), Neurology (59),
Gastroenterology (48), Dermatology (37), Hematology (34), Urology (32),
Vascular Surgery (29), Plastic Surgery (22), Pathology (19), Endocrinology (14),
Oncology (6), Rheumatology (3), Surgical Oncology (3), Pediatric Surgery (7), Pediatrics (1)

### Cycle 4 specialties (10 — all 0 new, saturation confirmed)
Neurological Surgery, Pediatric Nephrology, Pediatric Hematology-Oncology, Infectious Disease,
Clinical Cardiac Electrophysiology, Pediatric Pulmonology, Pediatric Rheumatology,
Clinical Neurophysiology, Child Abuse Pediatrics, Medical Toxicology

## Alternative Sources Tested (Aug 22)

| Source | Result |
|--------|--------|
| Legacy.com paid-obits sitemaps | 4 Fresno entries found (deceased names only) — pages return 403 Forbidden, guestbook API returns 404 |
| Echovita sitemap | 0 Fresno entries in 2,500 URLs |
| FEC API (api.open.fec.gov) | Blocked — API_KEY_MISSING |
| FEC bulk download | Impractical — 1.7GB ZIP file |
| Google Maps / Yelp | Not tested — would need API key |
| Direct business URLs | Not tested — can't find URLs without web search |

## Cycle Results (Aug 22)

| Metric | Value |
|--------|-------|
| Total new NPI leads inserted | 853 |
| Total phones inserted | 853 |
| Total orphaned leads linked | 931 |
| Pipeline total | 747,818 |
| Fresno metro in pipeline | 746,145 |
| Remaining orphans | 0 |
| NPI API status | Fully saturated (100% dup rate) |
