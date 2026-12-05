# NPI Suburb Gap-Fill — Lead Discovery Pattern

A proven technique for any Oliabo city scout: identify suburbs with low NPI coverage, then run targeted API queries across wellness-relevant taxonomies. This filled **8,979 new providers across 65 Chicago suburbs** in ~5 minutes of API crawling + ~5 seconds of batch inserting (Jul 11, 2026).

## When to Use

- Existing NPI data for your city is concentrated in a few large suburbs
- Suburbs with <100 entries exist (check via prefix scan below)
- You have 5-10 minutes available in a cycle

## Step 1: Identify Gaps via Prefix Scan

On `people_unified.people`, `LIKE` and `GROUP BY` queries time out on 200M rows. Use a **prefix range scan** on the indexed `source` column:

```bash
PGPASSFILE=/home/successbrian/.pgpass psql -h 127.0.0.1 -p 5432 -U memory_writer \
  -d people_unified -tA -c \
  "SELECT source, COUNT(*) as cnt FROM people.people
   WHERE source >= 'npi_chicago_' AND source < 'npi_chicagp' AND state='IL'
   GROUP BY source ORDER BY cnt DESC;"
```

For other cities, adjust the prefix bounds:
| City | Low bound | High bound |
|------|-----------|------------|
| Chicago | `npi_chicago_` | `npi_chicagp` (next char) |
| Atlanta | `npi_atlanta_` | `npi_atlantb` |
| Nashville | `npi_nashville_` | `npi_nashvillf` |
| Edina | `npi_edina_` | `npi_edinb` |

**Why this works (index on `source` already exists):** PostgreSQL's B-tree index on source can do a range scan without touching 200M rows. The bounds work by lexicographic ordering: `'npi_chicago_a%'` via `>= 'npi_chicago_' AND < 'npi_chicagp'` (the next ASCII character after underscore is 'a', and the one after 'npi_chicago_' suffix is 'npi_chicagp' which catches all suburb suffixes).

## Step 2: Build Target Suburb List

From the prefix scan output, select suburbs with **cnt < 100**. These are your gap suburbs. Filter out:
- Out-of-state entries accidentally tagged with a `npi_chicago_*` source (e.g. Dallas, Seattle, Denver)
- Suburbs where all taxonomies were already exhausted (verified in step 3)

Target list size: 40-80 suburbs per cycle keeps API calls manageable.

## Step 3: Run NPI API Crawl

The NPI Registry API at `https://npiregistry.cms.hhs.gov/api/` is free, no auth.

**Recommended taxonomies for Oliabo (wellness-adjacent):**
```
chiropractor, nutritionist, acupuncturist, massage therapist,
physical therapist, nurse practitioner, dietitian, social worker,
psychologist, occupational therapist, physician, optometrist,
pharmacist, dentist
```

**Script pattern** (write to /tmp/, execute from disk):
```python
import json, urllib.request, time, urllib.parse

def fetch_npi(city, state, tax_desc):
    params = [("version","2.1"),("state",state),("city",city.lower()),
              ("taxonomy_description",tax_desc),("limit","200")]
    url = "https://npiregistry.cms.hhs.gov/api/?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "...Mozilla/5.0..."})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.loads(r.read().decode())
    # Extract: basic.first_name, basic.last_name, addresses[].telephone_number,
    # taxonomies[].desc, number (NPI)
    return providers  # list of dicts

SUBURBS = [("Alsip","IL"), ("Blue Island","IL"), ...]  # gap suburbs
TAXONOMIES = ["chiropractor", "nutritionist", ...]

for city, state in SUBURBS:
    for tax in TAXONOMIES:
        providers = fetch_npi(city, state, tax)
        all_providers.extend(providers)
        time.sleep(0.3)  # rate limit: ~1K queries/day/IP
```

**⚠️ Collect-all-then-insert timeout risk:** With 49+ suburbs × 14 taxonomies, the crawl phase alone takes 4-8 minutes (686+ API calls × 0.35s delay + network latency). If the script collects ALL providers first and only inserts at the end, a timeout during the crawl loses everything. **Always use incremental inserts** — insert every 3-5 suburbs so partial results survive a timeout. See Step 4 incremental-insert variant below.

**Rate limit:** ~1,000 queries/day per IP. A 65-suburb × 14-taxonomy crawl = 910 calls = under daily limit. Use 0.3-0.5s delay.

## Step 4: Dedup and Insert

**Noise filter:** Skip names matching: `brand, independent, starter, annual, mlm, creek, walk, time, your, of, her, consultant, director, manager, coordinator, specialist, assistant, president, ceo, owner, trainer, instructor, coach, nurse, doctor, inc, llc, corp, company, group, services, center, care, health, wellness, fitness, studio, clinic, hospital, medical, practice`

**Batch insert with psycopg2** (500 rows/batch):
```python
import psycopg2, psycopg2.extras, json

conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
rows = [(p["fn"], p["ln"], p["city"], "IL",
         f"npi_{city_slug}_{p['city'].lower().replace(' ', '_')}", 55,
         p["tax"], ["geo:chicago_25mi"], phone,
         json.dumps({"npi": p["npi"], "taxonomy": p["tax"]}))
        for p in clean_providers]

for i in range(0, len(rows), 500):
    batch = rows[i:i+500]
    psycopg2.extras.execute_values(cur,
        "INSERT INTO people.people "
        "(first_name,last_name,city,state,source,lead_score,"
        "occupation,tags,whatsapp,extra_data) VALUES %s",
        batch, template="(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)",
        page_size=500)
    conn.commit()
```

**Skip pre-check against 200M table** — it times out. Accept potential duplicates and dedup later via periodic cleanup.

### Incremental-Insert Variant (for large crawls — 40+ suburbs)

When crawling 40+ suburbs, the collect-all-then-insert pattern risks losing data to a 10-minute timeout. Instead, insert after every 3 suburbs:

```python
BATCH_INTERVAL = 3  # suburbs per incremental insert
current_batch = []

for idx, suburb in enumerate(GAP_SUBURBS):
    for tax in TAXONOMIES:
        providers = fetch_npi(suburb, state, tax)
        current_batch.extend(providers)
        time.sleep(0.35)
    
    # Insert incrementally every N suburbs
    if (idx + 1) % BATCH_INTERVAL == 0 or idx == len(GAP_SUBURBS) - 1:
        insert_batch(current_batch)  # dedup + insert
        current_batch = []
```

The `insert_batch()` function does: dedup by (fn, ln) pair, then `execute_values` into `people.people`, then (if permissions allow) into `ecosystem_central.lead_scraper.oliabo_leads`.

## Results (Chicago, Jul 11, 2026)

| Metric | Value |
|--------|-------|
| Suburbs crawled | 65 |
| Taxonomies per suburb | 14 |
| API calls | 882 |
| Raw providers found | 9,411 |
| After noise filter | 8,979 |
| Insertion time | ~3 seconds (18 batches of 500) |
| Total API time | ~4.5 minutes (with 0.3s delay) |

## Results (Chicago, Jul 12, 2026 — Incremental Insert)

| Metric | Value |
|--------|-------|
| Suburbs crawled | 49 |
| Taxonomies per suburb | 14 |
| API calls | 686 |
| Raw providers found | 8,329 |
| Deduped inserted (people_unified.people) | 8,249 |
| Pipeline entries seeded (people.pipelines) | 17,228 |
| Total API time | ~7 min (with 0.35s delay) |
| Incremental insert interval | Every 3 suburbs |

## Results (Atlanta, Jul 12, 2026 — 43 Suburb Gap-Fill)

| Metric | Value |
|--------|-------|
| Suburbs crawled | 43 |
| Taxonomies per suburb | 14 |
| API calls | 602 |
| Raw providers found | 3,934 |
| Newly inserted (people.people) | 1,102 |
| Seeded into pipeline | 1,102 |
| Total API time | ~7 min (with 0.35s delay) |
| Insertion interval | Every 3 suburbs |
| NPI coverage before | 44 suburbs represented |
| NPI coverage after | 87 suburbs represented |

**Pre-crawl gap suburbs (< 100 entries):** 43
**Post-crawl still < 100 (natural limits):** 15 (tiny towns: Lovejoy, Lake City, Waleska, Pine Lake, Hogansville, Oxford, Temple, Zebulon, Berkeley Lake, Holly Springs, Social Circle, Palmetto, Auburn, Senoia)

## Per-Suburb Yield Before/After

| Suburb | Before | After |
|--------|--------|-------|
| Homewood | 32 | 303 |
| Matteson | 18 | 172 |
| Oswego | 41 | 300 |
| Huntley | 33 | 241 |
| Cicero | 162 | 333 |
| Yorkville | 30 | 248 |
| Grayslake | 462 | 601 |
| Wheeling | 235 | 447 |

## Pitfalls

1. **Prefix scan bound is city-specific.** The `AND source < 'npi_chicagp'` bound works because `'p'` > `'_'` and excludes `'npi_chicago_chicago'` etc. For a different city, find the next ASCII character after the shortest possible suburb suffix.

2. **Some NPI suburbs return out-of-state entries.** The API returns what the provider registered as their practice location, so a provider with an office in Chicago but billing in Dallas will show Dallas as city. Filter these out during insertion.

3. **Individual inserts are a bottleneck.** `psycopg2.extras.execute_values` with page_size=500 is ~100x faster than individual INSERT statements. Always batch.

4. **⚠️ `source LIKE` times out on 200M rows — use range scan instead.** Attempting `SELECT COUNT(*) FROM people.people WHERE source LIKE 'npi_atlanta_%' AND state = 'GA'` triggers a full table scan and times out at 10s. The `source` column has a B-tree index that only works with **exact match** (`=`) or **range scan** (`>= AND <`). Never use `LIKE 'npi_%'`, `LIKE 'npi_atlanta_%'`, or any prefix wildcard on source. Use the range-scan bounds from Step 1 instead.

5. **NPI API returns NPI-2 (organization) entries** for some taxonomies. Filter by checking `enumeration_type` — we want `NPI-1` (individual) only. Skip entries with no `first_name` / `last_name`.

6. **Taxonomy description can be None.** Always fall back to the search taxonomy: `(taxonomies[0].get("desc") or tax_desc)`.

7. **Phone numbers from NPI are work phones** (LOCATION address). These are real but may ring to a clinic front desk, not the provider directly. Score accordingly (lead_score=55 vs 70+ for personal contact).

8. **`successbrian@local socket` lacks INSERT on ecosystem_central tables.** The local socket user (`successbrian@/var/run/postgresql`) can INSERT into `people_unified.people` but NOT into `ecosystem_central.lead_scraper.oliabo_leads` or `ecosystem_central.lead_scraper.agent_reports`. For those, use the `memory_writer` user via TCP with PGPASSFILE. If the dual-write fails for ecosystem_central, the people.people insert still succeeded — the leads exist in the pipeline even without a scraper-table entry. The pipeline seed (INSERT INTO people.pipelines from people.people) also works from the local socket.
