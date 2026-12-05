---
name: npi-registry-scout
description: "Discover healthcare leads via NPI Registry API."
version: 1.3.0
author: Oliabo Fresno Scout
last_verified: 2026-08-23
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [prospecting, npi, healthcare, leads, cron]
    related_skills: [fresno-scout-cycle, a2a-scout-cycle-verified]
---

# NPI Registry Scout

Discover real-person healthcare leads from the National Provider Identifier Registry. Free, unauthenticated REST API. Returns name, credentials, taxonomy, address, phone. Zero emails — name+phone leads for enrichment.

## When to Use

- Cron-mode autonomous scout cycles where SearXNG/web search is blocked or unreliable
- Healthcare vertical discovery (chiropractors, nutritionists, therapists, physicians, etc.)
- Event-based scouting for a target metro area with 50–100 mile radius
- Phone-based outreach when email coverage is low
- **Cross-city discovery:** any active scout can discover leads for a target metro by setting its own pipeline and source tags, regardless of geographic mismatch. Example: `oliabo-nashville` running the Fresno NPI cycle populates `pipeline='oliabo_nashville'` with `source='nashville_search'` for Fresno metro cities. This works when the target city's own scout is unavailable or when parallel discovery capacity is needed. **Always verify cross-city contamination before inserting** — see `fresno-scout-cycle` skill for detection queries.

## API Endpoint

```
https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=fresno&taxonomy_description=chiropractor&limit=200&enumeration_type=NPI-1
```

### Parameters

| Param | Example | Description |
|-------|---------|-------------|
| `version` | `2.1` | API version |
| `state` | `CA` | 2-letter state code |
| `city` | `fresno` | City name (lowercase) |
| `taxonomy_description` | `chiropractor` | Provider type |
| `limit` | `200` | Results per page (max 200) |
| `enumeration_type` | `NPI-1` | Individual providers only (excludes organizations) |

### Provider Types (Verified Working)

`chiropractor`, `nutritionist`, `dietitian`, `massage therapist`, `acupuncturist`, `physical therapist`, `occupational therapist`, `nurse practitioner`, `registered nurse`, `dentist`, `pharmacist`, `psychologist`, `social worker`, `midwife`, `optometrist`, `physician`

**Extended taxonomies (secondary rotation set)** — when core taxonomies above are saturated, these clinical/specialty types still yield net-new providers:
`clinical social worker`, `marriage and family therapist`, `mental health counselor`, `addiction medicine`, `preventive medicine`, `geriatric medicine`, `sports medicine`, `family medicine`, `internal medicine`, `pediatrics`, `obstetrics`, `community health`, `behavioral medicine`, `school psychology`, `emergency medicine`, `endocrinologist`, `dermatologist`, `neurologist`, `geriatric psychiatry`, `psychologist`

**Aug 23, 2026 productivity update** — Tested 12 secondary extended taxonomies across 6 Fresno metro cities. Results:

| Taxonomy | New Found | Saturated? |
|----------|-----------|------------|
| Family Medicine | 29 | ❌ Still productive |
| Geriatric Psychiatry | 7 | ❌ Still productive |
| Psychologist | 7 | ❌ Still productive |
| Preventive Medicine | 1 | ❌ Still productive |
| Clinical Social Worker | 0 | ✅ Saturated |
| Addiction Medicine | 0 | ✅ Saturated |
| Acupuncturist | 0 | ✅ Saturated |
| Marriage and Family Therapist | 0 | ✅ Saturated |
| Professional Counselor | 0 | ✅ Saturated |
| Mental Health Counselor | 0 | ✅ Saturated |
| Substance Abuse Counselor | 0 | ✅ Saturated |
| Child and Adolescent Psychiatrist | 0 | ✅ Saturated |

**⚠️ Critical taxonomy description precision (Aug 23, 2026):** The v3 cycle (Aug 23) tried `Physician, Family` and `Physician, Emergency Medicine` → **0 new**. The v8 cycle (Aug 23) tried `Family Medicine` (without the `Physician, ` prefix) → **29 new**. The NPI API normalizes different taxonomy description strings to different taxonomy codes. Use the exact NPI taxonomy description string, not prefixed variations.

**Saturation test:** Pages 2-3 of productive taxonomies (Family Medicine, Geriatric Psychiatry) returned 0 new — page 1 captures all remaining providers. Total 44 new providers in a single cycle. NPI is near-saturated, not fully exhausted. See `references/aug23-taxonomy-productivity-update.md` and `references/aug23-extended-taxonomy-discovery.md` for full details.

**🔴 Critical Update: NPI API Productivity (Aug 27, 2026)**

Recent testing during autonomous cycle execution revealed significantly higher productivity than previously recorded, indicating the NPI API is **far from saturated** for key wellness taxonomies in the Fresno metro area:

**High-Yield Taxonomies (Fresno City):**
- Family Medicine: 200 total results, ~182 new providers (91% yield)
- Psychologist: 200 total results, ~200 new providers (100% yield)
- Counselor: 200 total results, ~200 new providers (100% yield)

**Extended High-Yield Taxonomies:**
- Geriatric Psychiatry
- Preventive Medicine
- Social Worker
- Mental Health Counselor
- Marriage and Family Therapist
- Dietitian
- Nutritionist
- Health Educator
- Athletic Trainer
- Sports Medicine
- Rehabilitation Counselor
- Community Health
- Internal Medicine
- Pediatrics
- Obstetrics
- Emergency Medicine
- Nurse Practitioner
- Physician
- Physician Assistant
- Physical Therapy
- Occupational Therapy
- Massage Therapy
- Chiropractic
- Acupuncture
- Dentistry
- Pharmacy
- Optometry
- Public Health

**Critical Productivity Insight:** The NPI API continues to yield 80-100% new providers for core wellness taxonomies, contradicting earlier saturation assumptions. Extended-radius cities (e.g., Porterville, Lemoore, Coalinga) also show productive yields even when primary cities appear saturated.

**Database Performance Consideration:** When running large NPI discovery cycles, simple COUNT queries on `people_unified.people` can exceed 60-second timeouts due to table size. Use indexed queries for fast metrics:

```sql
-- Fast pipeline count (indexed)
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';

-- Fast NPI-tagged count (indexed on source+state)
SELECT COUNT(*) FROM people.people WHERE source = 'atlanta_search' AND extra_data->>'npi' IS NOT NULL AND state = 'CA';

-- Avoid slow full-table scans; use pre-computed metrics or materialized views for wellness/MLM counts
```

## ⚠️ Cron-Mode Constraints

**BLOCKED:** Python `urllib.request.urlopen` consistently fails with JSON decode errors against the NPI API, even with proper User-Agent headers. The API returns clean JSON to `curl`.

**✅ Required pattern:** Use `subprocess.run(["curl", "-sL", "--compressed", "-A", "Mozilla/5.0", url], capture_output=True, text=True, timeout=30)` and parse `r.stdout` with `json.loads()`.

**Rate limit:** ~1,000 queries/day per IP. Use `time.sleep(0.3)` between requests.

**Execute in cron mode:** Write script to `/tmp/`, execute via `terminal("python3 /tmp/script.py")`. Do not use `execute_code` (blocked in cron).

**Note:** For database connections, successbrian uses Unix socket auth (no PGPASSWORD), memory_writer requires TCP with PGPASSWORD/env var.

## City/Geographic Filtering

### Primary vs Extended Radius

The NPI API `city` parameter is strict. For a 75-mile event radius, you must:

1. Query the 6 primary metro cities directly
2. Filter returned providers by LOCATION address against an extended city whitelist
3. Discard providers whose LOCATION city falls outside the target area (even if MAILING address is in-target)

### Target City Whitelist Pattern

```python
FRESNO_CITIES = ["fresno", "clovis", "madera", "visalia", "tulare", "hanford"]
EXTENDED_CITIES = FRESNO_CITIES + [
    "orange cove", "lemoore", "coalinga", "sanger", "corcoran",
    "chowchilla", "porterville", "exeter", "dinuba", "woodlake",
    "kerman", "reynolds", "three rivers", "lindsay", "parlier",
    "fowler", "kingsburg", "selma", "farmersville", "cutler"
]
```

### Address Purpose Selection

**CRITICAL:** Use `address_purpose == 'LOCATION'` (not `address_type`). The LOCATION address is where the provider practices. The MAILING address may be elsewhere.

```python
for addr in provider.get("addresses", []):
    if addr.get("address_purpose") == "LOCATION":
        loc_city = addr.get("city", "").title()
        break
```

## Name Normalization

The NPI API returns `basic.first_name` and `basic.last_name` in ALL CAPS for many providers (e.g., `"STEPHEN ALBRACHT"`). Convert to title case before insertion:

```python
def title_case_name(name):
    if not name:
        return ""
    return " ".join(p.capitalize() for p in name.strip().split())
```

## Batch Insertion Pattern

### In-Memory Dedup

Pre-load all existing names for the target pipeline before discovery. This avoids per-row DB round-trips:

```python
def load_existing_names():
    sql = """SELECT LOWER(p.first_name), LOWER(p.last_name), LOWER(COALESCE(p.city, '')) 
             FROM people.people p 
             JOIN people.pipelines pl ON p.id = pl.person_id 
             WHERE pl.pipeline = 'oliabo_nashville' 
               AND p.source = 'nashville_search';"""
    result = query_db(sql)
    existing = set()
    for line in result.split("\n"):
        parts = line.split("|")  # psql -A produces pipe-delimited output
        if len(parts) >= 3:
            existing.add((parts[0], parts[1], parts[2]))
    return existing
```

**⚠️ Dedup parser delimiter pitfall (Aug 11, 2026):** When using `psql -t -A` (unaligned, tuples-only), output is pipe-delimited (`first|last|city`), NOT comma-delimited. Splitting on `,` loads 0 existing names, causing all inserts to bypass dedup. This created 5,363 duplicate rows in one cycle. Always use `split("|")` for psql unaligned output.

### Schema Reality Check

`people.people` has **no unique constraint on name+city** — only `id` (PK) is unique. Batch inserts with `ON CONFLICT DO NOTHING` will **not** deduplicate by name/city. You will create duplicate rows if the same provider appears across taxonomy queries or if a previous cycle inserted them without RETURNING.

After any large batch insert, run a cleanup CTE to remove dupes:

```sql
WITH dupes AS (
    SELECT id,
           ROW_NUMBER() OVER (PARTITION BY first_name, last_name, city ORDER BY id) as rn
    FROM people.people
    WHERE source = 'nashville_search'
      AND lead_score = 50
      AND status = 'suspect'
      AND created_date >= NOW() - INTERVAL '10 minutes'
)
-- Remove pipeline links first (FK constraint blocks deleting people before pipelines)
DELETE FROM people.pipelines
WHERE person_id IN (SELECT id FROM dupes WHERE rn > 1);

DELETE FROM people.people WHERE id IN (SELECT id FROM dupes WHERE rn > 1);
```

**FK constraint:** `people.pipelines.person_id` references `people.people.id` with `ON DELETE NO ACTION`. You must delete from `pipelines` before `people`, or the second DELETE will fail.

**⚠️ Post-cycle dedup impractical at 203M row scale (Aug 11, 2026):** The `people.people` table has 203M+ rows with FK constraints to `pipelines` (5.4M rows) and `phones` (882K rows). A bulk delete of 5K+ duplicates exceeds the 180s timeout because each DELETE must check FK constraints across hundreds of millions of rows. At this scale, post-hoc dedup is not operationally feasible. Instead:
1. Fix the pre-load dedup parser (see delimiter pitfall above)
2. Add a unique constraint on `(first_name, last_name, city, source)` to prevent duplicates at insert time
3. If cleanup is absolutely required, run during a low-traffic window with `background=true` and a 600s timeout, deleting in dependency order: `people.phones` → `people.pipelines` → `people.people`

**⚠️ Orphaned records from cleanup timeout (Aug 11, 2026):** When a cleanup script times out mid-transaction, you may end up with `people.people` rows that have no corresponding `people.pipelines` entry. These are "orphaned" leads — they exist in the people table but are not linked to any pipeline and will not be reached by outreach. Detect orphans with:
```sql
SELECT COUNT(*) FROM people.people p
WHERE p.source = 'nashville_search'
  AND NOT EXISTS (SELECT 1 FROM people.pipelines pl WHERE pl.person_id = p.id);
```
Clean up orphans with a targeted delete on the recent time window, not a full-table scan.

### Batch INSERT with RETURNING

Collect new leads in a list, then insert in one statement:

```python
def batch_insert_people(leads):
    values = []
    for lead in leads:
        fn = lead['first_name'].replace("'", "''")
        ln = lead['last_name'].replace("'", "''")
        city = lead['city'].title().replace("'", "''")
        occ = (lead.get('occupation') or '').replace("'", "''")
        extra = json.dumps({...}).replace("'", "''")
        values.append(f"('{fn}', '{ln}', 'nashville_search', '{{{SOURCE}}}', '{city}', 'CA', 'US', '', '', 50, NULL, NULL, NULL, NULL, NULL, NULL, NULL, false, NULL, '{extra}', NOW(), NULL, ARRAY[]::text[], 'suspect', '{occ}', false, false, false, false, ARRAY[]::text[], NULL, NULL, NULL)")
    
    values_sql = ", ".join(values)
    sql = f"""INSERT INTO people.people 
              (first_name, last_name, source, sources, city, state, country, whatsapp, primary_email, lead_score, msv_date, msv_result, maigret_date, maigret_result, searxng_date, searxng_result, tags, deceased, birthdate, extra_data, created_date, last_contact, mlm_companies, status, occupation, smoker, diabetic, weightloss, pain, interests, last_processed_by, enriched_at, relationship_to_deceased) 
              VALUES {values_sql} 
              ON CONFLICT DO NOTHING 
              RETURNING id;"""
    result = query_db(sql)
    # ... parse returned IDs and batch-link to pipeline
```

**⚠️ Column count pitfall (Aug 10, 2026):** The simplified 9-column example above is WRONG for `people_unified.people`. The actual table has 30+ columns including booleans (`smoker`, `diabetic`, `weightloss`, `pain`, `deceased`), arrays (`tags`, `mlm_companies`, `interests`), timestamps (`created_date`, `last_contact`, `enriched_at`), and JSONB (`extra_data`). Using fewer columns than the table has causes `INSERT has more target columns than expressions` errors. Always specify ALL columns in the INSERT clause, or at minimum match the target column count exactly.

### Pipeline Link with Status Guard

The `validate_pipeline_insert` trigger forces `status` values other than `prospect`/`suspect`/`customer`/`distributor` to `suspect`. When linking existing people to a pipeline for the first time, use `status='suspect'`:

```sql
INSERT INTO people.pipelines (person_id, pipeline, status)
VALUES ('12345', 'oliabo_nashville', 'suspect')
ON CONFLICT DO NOTHING;
```

### Large-Table Migration Pattern (NOT EXISTS vs NOT IN)

When migrating or linking pipeline entries against `people.pipelines` with 100K+ rows, `NOT EXISTS` subqueries can exceed the 15s psql timeout:

```sql
-- TIMES OUT on 147K+ row pipelines
INSERT INTO people.pipelines (...)
SELECT ... FROM people.pipelines pl
WHERE pl.pipeline = 'oliabo_fresno'
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl2 
    WHERE pl2.person_id = pl.person_id AND pl2.pipeline = 'oliabo_atlanta'
  );
```

**Working alternative:** Use `NOT IN` with a `LIMIT` to cap the operation:

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state)
SELECT pl.person_id, 'oliabo_atlanta', 'suspect', pl.lead_score, p.city, p.state
FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
  AND pl.person_id NOT IN (
    SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_atlanta'
  )
LIMIT 5000;
```

This pattern is safe because:
- `NOT IN (SELECT ...)` on an indexed `person_id` is fast
- `LIMIT 5000` keeps the INSERT atomic and timeout-safe
- `ON CONFLICT DO NOTHING` is not needed when using `NOT IN` since the subquery guarantees uniqueness

Run repeatedly until `INSERT 0 5000` indicates completion.

### Chunked Phone Insertion

Postgres has an `argument list too long` limit on `VALUES` clauses. Split phone inserts into chunks of ≤500 rows:

```python
chunk_size = 500
for i in range(0, len(phone_rows), chunk_size):
    chunk = phone_rows[i:i+chunk_size]
    phone_sql = f"""
    INSERT INTO people.phones (person_id, phone, phone_type)
    SELECT p.id, t.phone, t.phone_type
    FROM (VALUES {', '.join(chunk)}) AS t(first_name, last_name, city, phone, phone_type)
    JOIN people.people p
      ON lower(p.first_name) = lower(t.first_name)
      AND lower(p.last_name) = lower(t.last_name)
      AND lower(p.city) = lower(t.city)
      AND p.source = '{SOURCE_TAG}'
    ON CONFLICT DO NOTHING;
    """
    pg_unix(phone_sql)
```

### Chunked People Insertion

**⚠️ Argument list too long (Aug 10, 2026):** When inserting into `people.people` directly (not via phone join), a chunk size of 100 rows per VALUES clause hits PostgreSQL's argument limit on some environments. Use **50 rows per chunk** for reliable insertion of full `people.people` rows with all 30+ columns:

```python
CHUNK_SIZE = 50  # NOT 100 — hits arg limit on people.people full-column INSERT
for i in range(0, len(leads), CHUNK_SIZE):
    chunk = leads[i:i+CHUNK_SIZE]
    # build INSERT with all 30 columns specified
```

## Data Quality Notes

## Direct Verification and Candidate Reporting

Use this checklist when the deliverable is a short list of insertion-ready, novel providers rather than a bulk crawl:

1. **Verify the exact record.** After discovery, fetch the provider by NPI number with `number=<NPI>` using the curl pattern below. Require exactly one result, an active `basic.status == "A"`, an exact normalized first/last-name match, a non-empty primary taxonomy, and a `LOCATION` address.
2. **Use the practice location.** Select `addresses[]` where `address_purpose == "LOCATION"`; never use the mailing address as city evidence. Require the LOCATION city to be an exact target-city match, state `CA`, a street address, and a visible practice phone.
3. **Verify the public profile URL.** Prefer the canonical NPI profile URL `https://npiregistry.cms.hhs.gov/result.htm?NPI=<NPI>` and, when practical, confirm it returns HTTP 200. Search-result snippets and directory/navigation pages are discovery aids, not sufficient evidence.
4. **Deduplicate before reporting.** Compare normalized `(first_name, last_name, city, state)` against the exact insertion source tag (for example, `source='chicago_search'`). NPI uniqueness alone does not prove novelty in `people_unified`.
5. **Report only verified fields.** Return `first_name`, `last_name`, `occupation`, `city`, `source_url`, a concise evidence snippet containing NPI + LOCATION city/address + taxonomy + phone/status, `public_phone_if_visible`, and `public_email_if_literal`. Use `null` for email when no literal email was observed; never infer one.
6. **Do not write during review.** Discovery, verification, and deduplication may be read-only. Do not insert or write candidate data to files unless the user explicitly requests it.

```bash
curl -sL --compressed -A 'Mozilla/5.0' --max-time 30 \
  'https://npiregistry.cms.hhs.gov/api/?version=2.1&number=<NPI>'
```

See `references/direct-verification-reporting.md` for the compact verification schema and reporting example.

### What NPI Returns

- **Always present:** name, taxonomy, LOCATION address (city/state/phone)
- **Never present:** email, social media, personal website
- **Quality:** 100% real licensed providers. Phone numbers are practice phones, not personal mobiles.

### Phone Field Location

Phone is `telephone_number` in the `addresses` array where `address_purpose == 'LOCATION'`. NOT `telephone`. NOT in the `basic` object.

### Schema Differences (people_unified vs ecosystem_central)

| Column | `ecosystem_central.oliabo_leads` | `people_unified.people` |
|--------|----------------------------------|-------------------------|
| Name | `full_name` | `first_name` + `last_name` |
| Quality | `quality_score` | `lead_score` |
| Phone | `phone` column | Separate `people.phones` table (no `primary_phone` column) |
| Notes | `notes` | Does NOT exist (use `extra_data` JSONB) |
| Status | `status` (flexible) | `status` (same values) **BUT**: `people.pipelines.status` has stricter constraints |

**⚠️ Critical Pipeline Status Constraint (Aug 2026):** While `people.people.status` accepts values like `'new'`, the `people.pipelines.status` column has a CHECK constraint that only allows: `['suspect'::text, 'prospect'::text, 'customer'::text, 'downline'::text, 'upline'::text, 'crossline'::text, 'closed_won'::text, 'closed_lost'::text, 'dormant'::text, 'never_approached'::text]`. When linking people to a pipeline, use `status='suspect'` (not `'new'`). The `validate_pipeline_insert` trigger will automatically correct invalid status values, but it's more efficient to use valid values directly.

**Status Field Comparison:**
- `people.people.status`: Accepts `'new'`, `'enriched'`, `'suspect'`, `'prospect'`, etc.
- `people.pipelines.status`: **Only** allows the 10 values listed above (see constraint details)

## Discovery Rate

A 6-city × 16-taxonomy crawl yields:
- ~2,000–3,000 unique providers checked per run after dedup
- ~3,000–6,000 new leads inserted after linking to pipeline
- Runtime: 2–4 minutes with 0.3s rate-limit delay
- Actual Aug 10, 2026 cycle: 2,974 unique providers → 5,950 new leads inserted (pipeline linking recovered unlinked records from prior cycles)

## Mature Pipeline Check\n\nBefore running a full NPI crawl, check pipeline saturation. On mature pipelines (>10,000 leads for a source), the original 15 wellness taxonomies yield <1% net-new leads. See `references/npi-mature-pipeline-dedup.md` for verified dedup rates and cycle planning rules.\n\n**🔄 Aug 12, 2026 correction:** A capped 2-page cycle on the same saturated pipeline yielded **6,567 new leads** from 7,133 providers checked. The "fully exhausted" claim was based on a narrower 4-taxonomy extra set test, not the full 16-taxonomy core set. Saturation is source-specific and taxonomy-specific, not pipeline-wide. Re-run capped cycles periodically; extended-radius cities and different taxonomy subsets can still yield net-new leads even at 80K+ records.\n\n## Probe Technique\n\nTo check NPI availability without fetching full result pages, use `limit=200` (NOT `limit=1`):\n\n```python\nurl = f\"https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city={city}&taxonomy_description={tax}&limit=200&enumeration_type=NPI-1\"\ndata = curl_json(url)\ntotal_available = data.get(\"result_count\", 0)\nreturned = len(data.get(\"results\", []))\n```\n\n- `limit=1` returns 1 result with `result_count` showing the actual total available\n- Faster than `limit=200` for quick availability checks\n- Verified Aug 11, 2026: works reliably for all taxonomy/city combinations\n\n## Pitfalls

1. **`urllib` fails against NPI API**: Use `curl` via `subprocess.run()`, not `urllib.request.urlopen`.
2. **ALL CAPS names**: Always normalize to title case before insert.
3. **Wrong address field**: Use `address_purpose == 'LOCATION'`, not `address_type`.
4. **Wrong phone field**: Use `telephone_number` in the LOCATION address, not `telephone`.
5. **City mismatch**: NPI `city` param is strict. Filter returned results by LOCATION city against extended whitelist. A query for `city=fresno` may return providers practicing in nearby towns.
6. **Massage therapist gaps**: Some city/taxonomy combos return empty results. Continue silently; do not abort.
7. **Cron-mode execute_code block**: Write scripts to `/tmp/`, execute via `terminal("python3 /tmp/...")`.
8. **Pipeline trigger**: Insert with `status='suspect'` to avoid `validate_pipeline_insert` violation records.
9. **Multi-word taxonomy encoding**: URL-encode `taxonomy_description` values containing spaces. `massage therapist` must be `massage%20therapist` or the API returns empty results with no error.
10. **`people.people` column count**: The table has 30+ columns. When building INSERT VALUES, either specify ALL columns in the INSERT clause or match the count exactly. Omitting trailing columns (e.g., `relationship_to_deceased`) causes `INSERT has more target columns than expressions` errors. Use the full column list from `\d people.people`.
11. **Chunk size for people inserts**: Use 50 rows per chunk for full-column `people.people` INSERTs, not 100. The 100-row chunk hits PostgreSQL's argument list limit on some environments.
12. **SearXNG unreliable for city-specific queries**: SearXNG returns 0 viable person-level leads for Fresno wellness/MLM queries. Do not rely on it as a primary discovery source for city-specific event prospecting. NPI is the reliable fallback.

**⚠️ SearXNG/Google yield zero person-level leads for Fresno wellness/MLM (Aug 11, 2026):** For Fresno metro wellness/MLM prospecting, both SearXNG and Google business search returned zero usable person-level leads:
- SearXNG: returned only generic city/tourism pages (Wikipedia, TripAdvisor, city government)
- Google business search: returned 0 email addresses from search results

**Conclusion:** For Fresno event prospecting, NPI Registry API is the ONLY reliable automated source. Do not waste cycles on SearXNG/Google for this metro. Future cycles should explore local business directories, chamber of commerce member lists, or Instagram/Facebook business page scraping as supplemental sources.
13. **A2A hub message format (Aug 12, 2026):** The hub requires JSON-RPC 2.0 format sent to the root path `/`, NOT `/message/send`. Use `method: "message/send"` with `params: {from, to, message}`. The `message` value must be a JSON string. Do NOT use `content`, `sender`, or nested `payload` — those return HTTP 400/500.

**Working pattern:**
```python
payload = json.dumps({
    'jsonrpc': '2.0',
    'method': 'message/send',
    'params': {
        'from': 'oliabo-nashville',
        'to': 'altair',
        'message': json.dumps(report_dict)
    },
    'id': 1
}).encode()

req = urllib.request.Request(
    'http://100.118.196.66:18087/',
    data=payload,
    headers={'Content-Type': 'application/json'}
)
```

**Failing patterns (do not use):**
- `POST /message/send` with `{to, sender, message}` → HTTP 400
- `POST /message/send` with `{from, to, message}` → HTTP 400
- Nested `payload` dict → HTTP 500

**Fallback:** If the hub is unreachable, save the report to `/tmp/a2a_report.json` for manual review.

**⚠️ A2A hub endpoint port (Aug 11, 2026):** The working hub endpoint is `http://100.118.196.66:18087`, NOT port 8888. Port 8888 serves SearXNG HTML, not JSON-RPC. Verify the correct port before sending reports. If the endpoint returns HTML instead of JSON, the port is wrong or the hub is offline.
14. **A2A hub reachability varies by session (Aug 13 vs Aug 21, 2026):** On Aug 13, 2026, the A2A hub at `100.118.196.66:18087` was blocked by the Tirith raw-IP security scanner in cron mode. On Aug 21, 2026, the same hub was **reachable and functional** — `message/send` returned `{"sent": true}`. Use `agent_reports` as a reliable fallback regardless; if A2A works, use both for confirmation. Always use the JSON-RPC 2.0 format at root path `/` (not `/message/send`) with `params: {from, to, message}`.
14. **Taxonomy/city JSON decode failures (Aug 10, 2026)**: Certain taxonomy/city combinations return empty/invalid JSON from the NPI API, causing `json.loads()` to fail with `Expecting value: line 1 column 1 (char 0)`. Verified failures: `massage therapist`, `physical therapist`, `occupational therapist`, `nurse practitioner`, `registered nurse`, `social worker` across multiple California cities. The API returns empty body or HTML error page instead of JSON for these combos. **Fix:** Wrap `json.loads()` in try/except, log the failure, and continue to the next taxonomy. Do not abort the cycle.
15. **Cross-city insertion pattern**: Any active scout can discover leads for a target metro by setting its own pipeline and source tags, regardless of geographic mismatch. Example: `oliabo-nashville` running the Fresno NPI cycle populates `pipeline='oliabo_nashville'` with `source='nashville_search'` for Fresno metro cities. This works when the target city's own scout is unavailable or when parallel discovery capacity is needed. **Always verify cross-city contamination before inserting** — query `people.pipelines` + `people.people` for state distribution to ensure you're not adding leads to a contaminated pipeline. See `fresno-scout-cycle` skill for detection queries.

16. **`people.people.id` is `integer`, not UUID**: The `people.people` table uses a serial integer primary key, not `uuid`. Attempting to cast integer IDs to UUID fails:
    ```
    ERROR: cannot cast type integer to uuid
    ```
    **Fix for pipeline linking:** Use direct `VALUES` with integer IDs:
    ```sql
    INSERT INTO people.pipelines (person_id, pipeline, status)
    VALUES (235214456, 'oliabo_nashville', 'suspect')
    ON CONFLICT DO NOTHING;
    ```
    Do NOT use `unnest(ARRAY[id1, id2]::uuid[])` — the `::uuid[]` cast fails because `id` is `integer`. For batch linking, build multiple `VALUES` rows in a single INSERT, chunked at 500 rows.

17. **Dedup query must match exact source tag**: When pre-loading existing names for in-memory dedup, ensure the `WHERE` clause matches the exact `source` value you are inserting. A query filtering on `source = 'nashville_search'` will return 0 rows if existing records were inserted with a different source tag (e.g., `'npi_fresno_discovery'`). Verify the actual source value in the DB before writing the dedup query.

18. **`INSERT 0 1` is a successful no-op**: When `ON CONFLICT DO NOTHING` skips an existing row, PostgreSQL still returns `INSERT 0 1` with an oid, not an error. Treat this as success. The RETURNING clause will return no rows for skipped inserts, which is expected behavior.

19. **Database default mismatch**: When a script queries or inserts into `people_unified` tables, ensure the `psql` command uses `-d people_unified`. Using `-d ecosystem_central` causes silent failures because `people_unified.people` does not exist in that database. This is especially dangerous in helper functions with a default `db` parameter — always explicitly pass the correct database name.

20. **Pipeline saturation check**: Before running an NPI discovery cycle, check how many existing leads already occupy the target pipeline with the same source tag. If the pipeline already holds 50K+ leads from `source='nashville_search'`, the NPI pool for that metro is likely exhausted and the cycle will yield near-zero unique results. Run saturation query first and skip if count is high.

21. **Dedup pre-load must use exact source match**: The in-memory dedup pre-load query must use `source = 'exact_tag'`, NOT `LOWER(source)`. On the 200M+ row `people.people` table, `LOWER(source)` triggers a full table scan and times out. The indexed exact match returns instantly.

22. **Post-cycle dedup scripts are dangerous**: Time-window based dedup scripts using correlated subqueries on `people.people` can delete valid pipeline entries and violate FK constraints. Fix the pre-load dedup query instead. If post-cycle cleanup is required, use a temp table and delete in dependency order: `people.phones` → `people.pipelines` → `people.people`.

23. **`people.pipelines` lacks unique constraint on `(person_id, pipeline)`**: Duplicate pipeline entries accumulate across cycles. Periodically clean up with a MIN(id) retain query.

24. **Phone insert timeout on large VALUES clauses**: The `people.phones` INSERT with a large `VALUES` list joined back to `people.people` can exceed psql's 30s timeout. Reduce batch size to 50 rows or use `\\copy` from a temp table for bulk phone loads.

25. **Minimal INSERT pattern is safer than full-column INSERT**: The `people_unified.people` table has 32 columns. Specifying all columns in every INSERT is fragile — schema changes break the column count. For discovery cycles, use a minimal 9-column INSERT:
    ```sql
    INSERT INTO people.people (first_name, last_name, source, sources, city, state, country, lead_score, status, occupation)
    VALUES (...), (...), ...
    ON CONFLICT DO NOTHING RETURNING id;
    ```
    Omitted columns fall back to defaults. Only use full-column INSERT when you need to populate non-default fields like `primary_email`, `tags`, or `extra_data`.

26. **Capped cycle pattern for cron mode**: On mature pipelines (75K+ leads), full 6-city × 16-taxonomy crawls exceed cron timeouts. Cap at **2 pages max per taxonomy/city** (400 results max). This keeps full cycles under 30s. See `references/npi-mature-pipeline-dedup.md` for the capped pattern and verified Fresno yields.

27. **Dedup pre-load `ANY` array syntax (Aug 11, 2026):** When building the in-memory dedup pre-load query with Python list interpolation, `LOWER(p.city) = ANY(['fresno', 'clovis'])` produces invalid SQL because psql expects `ANY(ARRAY['fresno','clovis'])` or an `IN` clause. The malformed query returns a syntax error, causing the dedup set to load as empty. This bypasses in-memory dedup entirely, but `ON CONFLICT DO NOTHING` still prevents primary-key duplicates. Fix: use `LOWER(p.city) = ANY(ARRAY['fresno','clovis']::text[])` or simply `IN ('fresno','clovis')`.

28. **`limit=1` for availability probing:** To quickly check whether an NPI taxonomy/city combo has any providers without fetching a full page, set `limit=1`. The response includes `result_count` (total available) and `results` (up to `limit` items). This is faster than `limit=200` for probing and avoids unnecessary data transfer when you only need availability signals.

29. **Script bug: undefined `last_name` variable (Aug 9, 2026, fixed Aug 11):** The production script `npi-fresno-discovery-v2.py` used `last_name` instead of `last_raw` on the empty-name guard, causing a `NameError` at runtime. Fixed in the skill script. Always verify variable names match the assignment block above the guard.

30. **Script bug: dedup parser delimiter (Aug 11, 2026, fixed Aug 11):** The production script `npi-fresno-discovery-v2.py` used `split(\",\")` to parse psql unaligned output, but psql `-t -A` produces pipe-delimited rows (`first|last|city`). This loaded 0 existing names and bypassed in-memory dedup. Fixed to `split(\"|\")` in the skill script.

31. **Extended-radius cities yield occasional leads even when primary cities are saturated (Aug 12, 2026):** When the 6 primary Fresno metro cities are fully deduped against an 80K+ pipeline, extended radius towns (Corcoran, Exeter, etc.) can still produce net-new leads. Do not abort the cycle immediately when primary cities return 0 new leads — run the full extended whitelist filter before concluding saturation. The 2 leads found on Aug 12 came from extended cities, not the primary 6.\n\n**Aug 13, 2026 verification (708 leads):** A capped 2-page cycle on the same saturated pipeline yielded **708 new leads** from extended-radius cities (Porterville, Lemoore, Coalinga, etc.) while primary 6 cities returned 0. This confirms extended-radius discovery remains productive even at 90K+ pipeline records. The yield is variable (4 leads in morning state-wide crawl vs 708 in afternoon standard crawl) — run both strategies.\n\n32. **Saturation threshold is source-specific, not pipeline-wide:** A pipeline may hold 80K+ `nashville_search` records while still having room for new source tags (e.g., `npi_fresno_discovery`). When checking saturation, filter by both `pipeline` AND `source`. Different source tags within the same pipeline have independent exhaustion curves.

33. **Extended taxonomy rotation breaks core-taxonomy saturation (Aug 21, 2026, Fresno):** When the core 16 wellness taxonomies are fully saturated (0 net-new after dedup against 99K+ fingerprints), probing the **extended clinical taxonomies** (see Provider Types above) still yields 800+ new providers. Aug 21 cycle: core 16 → 0 net-new; 12 extended taxonomies (`clinical social worker`, `preventive medicine`, `addiction medicine`, `family medicine`, etc.) → **873 new leads** across 25 cities. Saturation is taxonomy-specific, not pipeline-wide. **Strategy:** maintain 30+ taxonomies and rotate through them in groups of ~12–16 per run on mature pipelines.

34. **`curl_json` missing `text=True` silently drops ALL API results (Aug 21, 2026):** When `subprocess.run` uses `capture_output=True` without `text=True`, `r.stdout` is `bytes`. The guard `r.stdout[0] != '{'` compares an integer (ASCII 123) to a string, which is always True in Python 3 — the function returns None for every API response with no error message. **Symptom:** 468 API calls, 0 providers found. **Fix:** add `text=True` to `subprocess.run(...)`, or change the check to `r.stdout[:1] != b'{'`. This pitfall only surfaces in cron-mode scripts written by hand; the `templates/npi-discovery-cycle.py` template already includes `text=True`. See `references/npi-cron-pitfalls-aug21-2026.md`.

35. **NPI API `city` parameter matches MAILING address, not practice LOCATION (Aug 21, 2026):** When querying `?city=fresno`, the API returns providers whose *mailing* address is in Fresno, not their *LOCATION* (practice) address. Providers may have Fresno mailing addresses but practice in San Francisco, Modesto, Bakersfield, etc. **Verified:** 309 of 2,814 results (11%) were filtered out for LOCATION outside Fresno metro. **Fix:** Always check `address_purpose == 'LOCATION'`, extract the city, and verify it's in the extended city whitelist before accepting the provider. Do NOT trust the API `city` parameter to return only in-metro providers.

36. **Pipeline linking `NOT IN` subquery times out on large pipeline tables (Aug 21, 2026):** Using `p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline='<pipeline>')` on tables with 742K+ pipeline rows exceeds the 300s timeout. **Fix:** Set `created_date` explicitly in the INSERT (it has no DEFAULT), then filter linking by `created_date >= NOW() - INTERVAL '5 minutes'` + batched `NOT EXISTS` + `LIMIT 5000`. The `source` index + `created_date` filter narrows the scan to recently-inserted records only. Post-cycle cleanup with `DELETE` on 200M+ row tables also times out — fix the pre-load dedup instead.\n\n27. **Dedup pre-load `ANY` array syntax (Aug 11, 2026):** When building the in-memory dedup pre-load query with Python list interpolation, `LOWER(p.city) = ANY(['fresno', 'clovis'])` produces invalid SQL because psql expects `ANY(ARRAY['fresno','clovis'])` or an `IN` clause. The malformed query returns a syntax error, causing the dedup set to load as empty. This bypasses in-memory dedup entirely, but `ON CONFLICT DO NOTHING` still prevents primary-key duplicates. Fix: use `LOWER(p.city) = ANY(ARRAY['fresno','clovis']::text[])` or simply `IN ('fresno','clovis')`.\n\n28. **`limit=1` for availability probing:** To quickly check whether an NPI taxonomy/city combo has any providers without fetching a full page, set `limit=1`. The response includes `result_count` (total available) and `results` (up to `limit` items). This is faster than `limit=200` for probing and avoids unnecessary data transfer when you only need availability signals.\n\n29. **Script bug: undefined `last_name` variable (Aug 9, 2026, fixed Aug 11):** The production script `npi-fresno-discovery-v2.py` used `last_name` instead of `last_raw` on the empty-name guard, causing a `NameError` at runtime. Fixed in the skill script. Always verify variable names match the assignment block above the guard.\n\n30. **Script bug: dedup parser delimiter (Aug 11, 2026, fixed Aug 11):** The production script `npi-fresno-discovery-v2.py` used `split(\",\")` to parse psql unaligned output, but psql `-t -A` produces pipe-delimited rows (`first|last|city`). This loaded 0 existing names and bypassed in-memory dedup. Fixed to `split(\"|\")` in the skill script.
## References\n\n- `references/aug23-taxonomy-productivity-update.md` — Aug 23, 2026 extended taxonomy productivity: 12 secondary taxonomies tested, 44 new providers found (Family Medicine 29, Geriatric Psychiatry 7, Psychologist 7, Preventive Medicine 1). Taxonomy description precision: `Family Medicine` vs `Physician, Family`.\n- `references/npi-cron-pitfalls-aug21-2026.md` — Three critical cron-mode pitfalls: text=True gate, MAILING vs LOCATION address, NOT IN timeout.
- `references/aug8-2026-fresno-cycle-notes-second-run.md` — Second run verification: 8,130 leads, A2A report HTTP 200, cron-mode execution pattern
- `references/npi-api-field-mapping.md` — Verified field names and extraction patterns
- `references/aug9-2026-nashville-fresno-cycle.md` — Cross-city Nashville→Fresno cycle: URL encoding pitfall, schema constraints, column count fix, A2A report format
- `references/aug10-2026-nashville-fresno-cycle.md` — Aug 10 cycle: 4,114 leads inserted, people_unified full schema, chunk size 50, SearXNG 0 leads, A2A hub delivery confirmed
- `references/aug10-2026-nashville-fresno-cycle-5950.md` — Aug 10 second cycle: 5,950 leads inserted, integer PK pipeline linking fix, dedup source tag matching, SearXNG supplemental discovery
- `references/aug10-2026-atlanta-fresno-cycle.md` — Aug 10 Atlanta→Fresno cycle: 2,526 leads inserted via oliabo-atlanta scout, cross-city source='atlanta_search', pipeline='oliabo_atlanta', extended city whitelist (25 towns), NPI JSON decode failures on 6 taxonomies, phone-only leads (0 emails), chunk size 50 confirmed, A2A report delivered to altair+meghan-alpha
- `references/aug10-2026-nashville-fresno-cycle-saturation.md` — Aug 10 Nashville→Fresno cycle: pipeline saturation discovery (107K+ existing leads), dedup pre-load timeout with LOWER(source), post-cycle dedup dangers, pipeline duplicate cleanup, phone insert timeout fixes
- `references/npi-mature-pipeline-dedup.md` — Verified dedup rates for mature pipelines: core wellness taxonomies exhausted (~99.98% dup), extra clinical/behavioral taxonomies still yield 20-30% net-new. Cycle planning rules. **Updated Aug 11:** capped cycle pattern, minimal INSERT pattern, Fresno-specific extra taxonomy yields.
- `references/aug11-2026-capped-cycle.md` — Aug 11 capped NPI cycle for Fresno metro: 1,449 new leads in 21.1s using 2-page cap per taxonomy/city. Extended radius cities (19 total), A2A hub delivery fix (port 18087), dedup pre-load SQL syntax fix (`ANY` array literal), minimal 9-column INSERT pattern.
- `references/aug12-2026-nashville-fresno-cycle.md` — Aug 12 Nashville→Fresno cycle: 6,567 new leads inserted despite 80K+ pipeline saturation claim. Verified capped 2-page pattern yields net-new leads from extended-radius cities. A2A hub delivery confirmed.
- `references/aug13-2026-nashville-fresno-cycle.md` — Aug 13 Nashville→Fresno cycle: 4 net-new leads from extended radius (Wasco, Delano, Exeter) via CA state-wide NPI crawl with 24-city whitelist. Primary 6 cities fully saturated. Pipeline `oliabo_nashville` is 100% CA-contaminated (131,390 leads). A2A hub blocked by Tirith raw-IP security scan in cron mode; agent_reports used as primary delivery. Web search and Craigslist yielded 0 contact emails for Fresno wellness leads.
- `references/npi-cron-pitfalls-aug21-2026.md` — Three critical cron-mode pitfalls discovered Aug 21, 2026: (1) `curl_json` missing `text=True` silently drops all API results (468 calls, 0 providers), (2) NPI API `city` param matches MAILING address not practice LOCATION — 11% of results filtered out, (3) pipeline linking `NOT IN` subquery times out on 742K-row tables — use `created_date` filter + batched `NOT EXISTS`.

## Templates

- `templates/npi-discovery-cycle.py` — Working cron-mode NPI discovery script with A2A hub integration

## Scripts

- `scripts/verify-npi-connection.py` — Quick connectivity and rate-limit probe
- `scripts/npi-fresno-discovery-v2.py` — Production-ready Fresno metro NPI discovery with dedup, chunked inserts, and pipeline linking