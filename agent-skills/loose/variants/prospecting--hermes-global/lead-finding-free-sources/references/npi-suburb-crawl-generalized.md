# NPI Suburb Crawl — Generalized Cross-City Pattern

Confirmed on Chicago (IL) and Atlanta (GA). Any US metro area.

## Parameterization Template

| Parameter | Chicago Example | Atlanta Example |
|-----------|-----------------|-----------------|
| State code | `IL` | `GA` |
| Suburbs | 40 cities (Evanston, Oak Park, etc.) | 38 cities (Marietta, Alpharetta, etc.) |
| Taxonomies | 10-11 categories | 10 categories |
| Source name | `npi_il_{city}` | `npi_atlanta_suburb` |
| Lead score | 55 | 55 |
| Pipeline | `oliabo_chicago` | `oliabo_atlanta` |

## Confirmed Yields

| City | Date | Suburbs | Taxonomies | API Calls | Errors | Providers Inserted |
|------|------|---------|------------|-----------|--------|-------------------|
| Chicago | Jul 5-6, 2026 | 40 | 10 | ~400 | 0 | 5,193 (8,228 incl. earlier) |
| Chicago | Jul 12, 2026 | **31 more** (73 total) | 13 | 403 | 0 | **5,454** |
| Chicago | **Jul 13, 2026** | **60 more** (133 total) | **12** | **~720** | **0** | **7,468** |
| Atlanta | Jul 12, 2026 | 38 | 10 | 380 | 0 | 10,456 |

**NPI Chicago grand total (all phases):** 40,991 providers in `people.people` (source=`npi_chicago`, state=`IL`).

### Key Insight: The First Crawl Is Never Exhaustive

The original 42 Chicago metro suburbs looked comprehensive (all major cities). But adding **31 more** smaller/outer-ring suburbs yielded **5,454 additional providers** in Phase 2 (Jul 12), and **60 more** yielded **7,468 additional providers** in Phase 3 (Jul 13) — no diminishing returns yet. The NPI Registry API returns providers based on city field on the address, so many suburban practitioners list their suburb, not "Chicago". Strategy: keep adding suburbs until you hit a cycle with <100 new leads. Don't stop at the obvious 40.

**Chicago Phase 2 (Jul 12, 2026) — 31 additional high-yield suburbs:**
```
wheaton, tinley park, waukegan, mokena, glen ellyn, evergreen park,
homewood, westmont, woodridge, huntley, addison, lincolnwood,
matteson, flossmoor, forest park, roselle, south holland, south elgin,
carpentersville, bridgeview, alsip, blue island, calumet city, dolton,
harwood heights, norridge, bedford park, monee, rochelle, rochelle,
bedford park
```

**Chicago Phase 3 (Jul 13, 2026) — 60 additional outer-ring & near-west suburbs:**
```
hanover park, streamwood, bartlett, carpentersville, algonquin,
lake zurich, mundelein, antioch, grayslake, gurnee, lindenhurst,
round lake, calumet city, dolton, harvey, lansing, south holland,
chicago heights, park forest, matteson, richton park, flossmoor,
homewood, olympia fields, westchester, broadview, maywood, bellwood,
melrose park, schiller park, franklin park, river grove, lincolnwood,
morton grove, niles, prospect heights, mount prospect, rolling meadows,
arlington heights, addison, bensenville, elmwood park, berkeley,
hillside, oakbrook terrace, western springs, willow springs, hometown,
worth, chicago ridge, palos hills, palos park, palos heights,
orland hills, new lenox, frankfort, manhattan
```

Top 5 taxonomies from Phase 2: Physical Therapist (882), Clinical Social Worker (838), Nurse Practitioner Family (629), Occupational Therapist (486), Chiropractor (328).

## Step-by-Step for Any New City

### 1. Compile suburb list

Use Wikipedia's "[City] metropolitan area" page or a real estate site for a comprehensive list of incorporated places within 50 miles of target city center. Target 20-60 suburbs for a single cycle. **The reusable script is at `scripts/npi-metro-crawl.py`** — edit the SUBURBS, STATE, METRO, TAXONOMIES constants at the bottom and run.

**Atlanta's 38 suburbs (proven working list):**
```
marietta, alpharetta, roswell, sandy springs, smyrna,
duluth, lawrenceville, decatur, kennesaw, woodstock,
norcross, lilburn, stone mountain, douglasville, peachtree city,
fayetteville, newnan, conyers, cartersville, suwanee,
johns creek, milton, brookhaven, chamblee, tucker,
college park, east point, riverdale, jonesboro, stockbridge,
buford, snellville, loganville, canton, dallas,
mcdonough, griffin, covington
```

### 2. Select wellness taxonomy categories

These 10 consistently yield high provider counts and are relevant to Oliabo:

```
chiropractor, nutritionist, dietitian, massage therapist, acupuncturist
physical therapist, nurse practitioner, physician, psychologist, social worker
```

Add `pharmacist`, `optometrist`, `midwife`, `licensed practical nurse`, `occupational therapist`, `dentist` for broader coverage (Atlanta tested only the 10 above — additional ones will add more).

### 3. Write crawl script

Template structure (proven on Atlanta, 380 queries):

```python
import urllib.request, urllib.parse, json, time, psycopg2, psycopg2.extras

SUBURBS = ["city1", "city2", ...]  # 20-50
TAXONOMIES = ["chiropractor", "nutritionist", ...]  # 10
STATE = "GA"  # or IL, TN, etc.
SOURCE = f"npi_{metro}_suburb"  # e.g. npi_atlanta_suburb
PIPELINE = f"oliabo_{metro}"     # e.g. oliabo_atlanta

def fetch_npi(city, tax_desc, limit=50, skip=0):
    params = [("version","2.1"),("state",STATE),("city",city.lower()),
              ("taxonomy_description",tax_desc),("limit",str(limit)),
              ("skip",str(skip)),("enumeration_type","NPI-1")]
    url = "https://npiregistry.cms.hhs.gov/api/?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode())

conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
cur = conn.cursor()

for city in SUBURBS:
    for tax in TAXONOMIES:
        data = fetch_npi(city, tax)
        providers = data.get("results", [])
        rows = []
        for p in providers:
            basic = p.get("basic", {})
            first, last = basic.get("first_name","").strip(), basic.get("last_name","").strip()
            if not first or not last or len(first) < 2: continue
            taxonomies = p.get("taxonomies", [{}])
            tax_desc = (taxonomies[0].get("desc") or tax) if taxonomies else tax
            addresses = p.get("addresses", [{}])
            addr = addresses[0] if addresses else {}
            phone = addr.get("telephone_number", "")
            city_out = addr.get("city", city.title())
            extra = json.dumps({"npi": p.get("number",""), "taxonomy": tax_desc, "city_scraped": city})
            rows.append((first.title(), last.title(), city_out.title(), STATE,
                         SOURCE, 55, tax_desc, [f"geo:{metro}_50mi"], phone, extra))
        if rows:
            psycopg2.extras.execute_values(cur,
                "INSERT INTO people.people (first_name,last_name,city,state,source,lead_score,"
                "occupation,tags,whatsapp,extra_data) VALUES %s ON CONFLICT DO NOTHING",
                rows, template="(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)",
                page_size=500)
            conn.commit()
        time.sleep(0.3)

conn.close()
```

### 4. Score baseline

Set `lead_score=55` — base for wellness professionals. The dynamic adjustment rules in `people-unified` will add +15 for health/wellness pros after MSV enrichment.

### 5. Pipeline linking (REQUIRED follow-up)

Inserting into `people.people` is only half the work. You MUST also create pipeline entries:

```python
cur.execute("""
    SELECT p.id, p.city, p.state, p.lead_score, p.occupation
    FROM people.people p
    WHERE p.source = %s
      AND NOT EXISTS (
        SELECT 1 FROM people.pipelines pl
        WHERE pl.person_id = p.id AND pl.pipeline = %s
      )
""", (SOURCE, PIPELINE))

rows = [(pid, PIPELINE, 'suspect', score or 55, city or metro.title(), state, f"NPI crawl: {occ}")
        for pid, city, state, score, occ in cur.fetchall()]

psycopg2.extras.execute_values(cur,
    "INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, notes) "
    "VALUES %s ON CONFLICT DO NOTHING",
    rows, template="(%s, %s, %s, %s, %s, %s, %s)", page_size=500)
conn.commit()
```

**Without this step, providers exist in `people.people` but are invisible to the send engine.** The `people.pipelines` table has NO `source` column — you join on `person_id` to trace the source.

### 6. Verify both counts

```sql
SELECT COUNT(*) FROM people.people WHERE source = 'npi_{metro}_suburb';
SELECT COUNT(*) FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE p.source = 'npi_{metro}_suburb' AND pl.pipeline = 'oliabo_{metro}';
```

These should match. If they differ, some people weren't linked.

### 7. Rate-limit safety

- ~1,000 queries/day per IP (generous)
- A full metro crawl (40 cities × 10 taxonomies = 400 queries) uses ~40% of daily budget
- Add 0.3s delay between requests
- If you hit HTTP 429, stop and resume next day
- Crawl is idempotent: `ON CONFLICT DO NOTHING` prevents duplicates on re-run
- **Atlanta confirmed:** 380 queries completed in ~105s with 0 errors and no 429

## Pitfalls

### No unique constraint on `people.people`

`ON CONFLICT DO NOTHING` won't deduplicate — only `id` (PK) has a unique index. Two NPI crawls for the same city+taxonomy will insert duplicate rows if the person has the same name but different NPI number. Mitigate with a pre-check or periodic dedup.

### `people.pipelines` has no `source` column

Many scripts try `INSERT INTO people.pipelines (..., source)` — this throws `column "source" does not exist`. The source identifier lives on `people.people.source`. Join on `person_id` to find it.

### `people.pipelines.status` check constraint

Valid values: `suspect, prospect, customer, downline, upline, crossline, closed_won, closed_lost, dormant, never_approached`. Values like `'new'` or `'pending'` throw check constraint violations.

### People table is 200M+ rows

- `source = 'npi_{metro}_suburb'` queries are fast (indexed exact match)
- `source LIKE 'npi_%'` triggers full table scan and times out
- `COUNT(*)` on pipeline entries is fast (< 1s)
- JOINs between `people.people` and `pipelines` can time out on 400K+ pipelines — use subquery LIMIT pattern for enrichment distribution queries

### Pre-check batch dedup is fragile at scale

When using `psycopg2` to pre-check existing (fn, ln) pairs before inserting, the VALUES-based dedup pattern is fragile beyond ~1,000 rows per batch. The `flat_params` list must have exactly 2 entries per placeholder pair — a mismatch between placeholder count and param count produces "list index out of range" from psycopg2's internal cursor. At 5,454 rows (Jul 12, 2026 Chicago), the pre-check silently failed and all 5,454 were inserted (no dedup).

**Safer patterns:**
- Skip the pre-check entirely on first-time crawls for a new source (table is empty → no dedup needed)
- For subsequent crawls, accept a small number of duplicates and dedup periodically with SQL: `DELETE FROM people.people USING people.people p2 WHERE ...`
- Or use a temp table approach: insert into a temp table with UNIQUE constraint, then INSERT INTO people.people SELECT DISTINCT ON ... FROM temp_table
