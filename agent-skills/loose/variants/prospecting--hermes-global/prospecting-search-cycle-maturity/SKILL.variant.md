---
name: prospecting-search-cycle-maturity
description: "Detect mature pipelines and filter noise for scout cycles."
version: 1.0.0
author: Oliabo Fleet
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [prospecting, scout-cycle, pipeline-maturity, noise-filtering, a2a-reporting]
    related_skills: [fresno-scout-cycle, oliabo-scout-cycle, lead-finding-free-sources, postgres-oliabo-inserts]
---

# Search Cycle Maturity — Cross-City Scout Patterns

Use when a scout cycle runs against a mature pipeline and needs to detect exhaustion, avoid inserting garbage, clean up bad records, and report accurately.

## Pipeline Maturity Detection

### Signal: NPI Exhaustion

When the NPI Registry API returns results but **every provider is already in the pipeline**, the wellness/healthcare taxonomy set for that city is exhausted.

**Check pattern:**
```python
npi_results = npi_query(city, taxonomy)
duplicates = [p for p in npi_results if is_duplicate(p.first, p.last, city)]
if len(duplicates) == len(npi_results):
    print(f"NPI exhausted for {city}/{taxonomy}")
```

**Action:** Stop NPI discovery for that city+taxonomy combination. Do not keep retrying with different skip values — if skip=0 returns all duplicates, skip=200 will too.

### Signal: Supplementary Source Noise Spike

When web search (SearXNG, Bing RSS, directory scraping) starts returning **business headings instead of person names**, the easy-discovery phase is over.

**Noise indicators:**
- Title = business name ("Best Therapy", "Fresno State", "Shop All")
- Name parts = role words ("Therapy", "Studio", "Center", "Catalogs", "Trainer")
- ALL CAPS single-word first names or nonsense combinations

**Action:** Switch from discovery to enrichment. The pipeline has enough names — find emails/phones for existing leads instead of finding new names.

## Garbage Data Prevention

### Pre-Insert Name Validation

Before inserting any lead from web search, validate the extracted name:

```python
NOISE_LAST_NAMES = {
    "tips", "services", "studio", "center", "clinic", "wellness", "fitness",
    "health", "nutrition", "massage", "chiropractic", "yoga", "gym", "store",
    "shop", "products", "reviews", "contact", "about", "home", "catalogs",
    "trainer", "therapy", "state", "logo", "thread", "salvatrucha"
}
NOISE_FIRST_NAMES = {
    "helpful", "welcome", "contact", "about", "home", "find", "shop",
    "best", "fresno", "metropolitan"
}

def is_person_name(first_name, last_name):
    fn = first_name.lower()
    ln = last_name.lower()
    if fn in NOISE_FIRST_NAMES or ln in NOISE_LAST_NAMES:
        return False
    if len(first_name) < 2 or len(last_name) < 2:
        return False
    return True
```

### Post-Insert Cleanup

If garbage slips through, clean it via pipelines first (FK constraint), then people:

```sql
DO $$
DECLARE
    r RECORD;
BEGIN
    FOR r IN SELECT id, first_name, last_name FROM people.people
             WHERE source = 'atlanta_search'
               AND (first_name IN ('Metropolitan','Madeira','Maras','Mara','Shop','Norwex','Fresno','Best')
                    OR last_name IN ('Thread','Logo','Salvatrucha','Si','Ms','Takes','All','Catalogs','State','Therapy','Trainer'))
    LOOP
        DELETE FROM people.pipelines WHERE person_id = r.id;
        DELETE FROM people.people WHERE id = r.id;
        RAISE NOTICE 'Deleted garbage: % % (id=%)', r.first_name, r.last_name, r.id;
    END LOOP;
END $$;
```

**Why pipelines first:** `people.pipelines.person_id` has a FK constraint to `people.people.id`. Deleting the person before the pipeline row throws `violates foreign key constraint`.

## Cross-City Scout Pattern

### Pattern: Atlanta Scout Targeting Fresno

The `oliabo-atlanta` agent can insert Fresno, CA leads into its own pipeline (`oliabo_atlanta`) for the Dream Big Fresno event.

**Insert pattern:**
```sql
INSERT INTO people.people (
    first_name, last_name, source, sources, city, state, country,
    primary_email, lead_score, occupation, created_date, ...
) VALUES (
    'John', 'Smith', 'atlanta_search', ARRAY['atlanta_search'],
    'Fresno', 'CA', 'US', '', 55, 'chiropractor', NOW(), ...
)
ON CONFLICT DO NOTHING;
```

**Pipeline link:**
```sql
INSERT INTO people.pipelines (
    person_id, pipeline, status, city, state, lead_score, ...
) VALUES (
    12345, 'oliabo_atlanta', 'suspect', 'Fresno', 'CA', 55, ...
)
ON CONFLICT DO NOTHING;
```

**Dedup check (case-insensitive):**
```sql
SELECT p.id FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND p.first_name = 'John'
  AND p.last_name = 'Smith'
  AND LOWER(p.city) = LOWER('Fresno')
LIMIT 1;
```

## A2A Reporting Pattern

### Correct RPC Call

The hub requires `from`, `to`, and `message` as top-level params. Do NOT use `sender` or `content`.

```python
import urllib.request, json

def rpc(method, params):
    data = json.dumps({"method": method, "params": params}).encode()
    req = urllib.request.Request(
        "http://100.118.196.66:18087",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode())

report = {
    "agent": "oliabo-atlanta",
    "cycle_type": "atlanta_search_cycle",
    "event": "Dream Big Fresno (Aug 15, 2026)",
    "new_leads_inserted": 3,
    "pipeline_total_ca": 23635,
    "wellness_mlm_ca": 791,
    "status": "complete",
    "timestamp": "2026-08-12 01:20:00"
}

for orch in ["altair", "meghan-alpha"]:
    rpc("message/send", {
        "from": "oliabo-atlanta",
        "to": orch,
        "message": json.dumps(report)
    })
```

### Ecosystem Central Report

```python
import subprocess, os

def save_ecosystem_report(summary, details_dict):
    env = {"PGPASSWORD": "Mem0ry_Wr1t3!2026"}
    details = json.dumps(details_dict)
    sql = f"""INSERT INTO lead_scraper.agent_reports
              (agent_name, report_type, summary, details)
              VALUES ('oliabo-atlanta', 'cycle', '{summary.replace("'", "''")}', '{details.replace("'", "''")}'::jsonb);"""
    subprocess.run(
        ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central", "-c", sql],
        capture_output=True, text=True, timeout=15, env=env
    )
```

## Pivot Decision Matrix

| Condition | Action |
|-----------|--------|
| NPI returns 100% duplicates for all 6 cities × all taxonomies | Stop NPI discovery |
| SearXNG/Bing returns >50% non-person names | Stop web discovery |
| Pipeline CA total > 20,000 with stable counts | Mature — pivot to enrichment |
| Same-day competitor in target city | Block cross-promo, focus on local pipeline only |

## Verified Session Results (Aug 11–12, 2026)

- NPI discovery: 546 queries, 0 new leads (all duplicates) → **exhausted**
- Web supplemental: 16 attempted inserts, 13 garbage removed, 3 retained
- Final pipeline: 23,635 CA leads, 791 wellness/MLM
- A2A reporting: confirmed working with `from` + `message` params

### Aug 12, 2026 — Atlanta Scout Fresno Cycle

- NPI discovery: 6 cities × 16 taxonomies → **4,057 candidates**, **0 new inserts** (100% duplicate rate)
- Pipeline total: **23,876** | Fresno metro (75-mi): **22,481**
- Sources: `atlanta_search` 17,210 | `npi_fresno_metro` 5,083 | FEC donors 1,086 | legacy cross-city 1,497
- SearXNG: 5 queries returned URLs, but direct site fetches **hung** (timeout) — confirmed Fresno supplementary source block
- Maturity verdict: **pipeline fully mature** for NPI + web discovery. Pivot to enrichment recommended.
