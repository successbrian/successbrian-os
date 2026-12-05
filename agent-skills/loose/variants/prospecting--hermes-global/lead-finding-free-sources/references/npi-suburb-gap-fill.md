# NPI Suburb Coverage Gap-Fill Strategy

## Why
The NPI Registry API has no rate limit monitoring — you can hit it hard but
it's still finite. Wasting requests on already-covered suburbs misses
underserved areas. The highest ROI is targeting suburbs with near-zero NPI
entries.

## Pre-Crawl: Check Existing Coverage

Before running any NPI crawl for a metro area, check which suburbs already
have coverage in the scraper table:

```sql
-- For ecosystem_central (oliabo_leads with NPI sources)
SELECT source, COUNT(*) FROM lead_scraper.oliabo_leads
WHERE source LIKE 'npi_<metro>_%'
GROUP BY source ORDER BY source;

-- For people_unified
SELECT source, COUNT(*) FROM people.people
WHERE source LIKE 'npi_<metro>_%' AND state = '<ST>'
GROUP BY source ORDER BY source;
```

## Identify Underserved Suburbs

From the coverage output, look for:
- **Major cities with < 30 entries** (e.g. Joliet IL had 0, Aurora had 7,
  Elgin had 3 — all major suburbs with 85K-200K population)
- **Any suburb with 0 entries** — these are guaranteed fresh
- **Entries from "micro" source** (e.g. `npi_chicago_micro` = 1,629) are
  likely a small subset — don't count them as full coverage

## Target Selection Criteria (in priority order)
1. Population > 50K AND existing NPI count < 50
2. Any suburb with 0 NPI entries
3. Suburbs with limited taxonomy diversity (e.g. only "dentist" entries, no
   "chiropractor" or "nutritionist")

## Crawl Pattern

```python
TARGETS = [
    ("joliet", "IL", "joliet"),      # ~150K pop, 0 in DB
    ("aurora", "IL", "aurora"),       # ~200K pop, 7 in DB
]

TAXONOMIES = [
    "chiropractor",      # wellness-adjacent
    "nutritionist",      # wellness-adjacent
    "acupuncturist",     # wellness-adjacent
    "massage therapist", # wellness-adjacent
    "physical therapist",# health/wellness
    "nurse practitioner",# healthcare
    "dietitian",         # wellness-adjacent
    "social worker",     # healthcare
    "psychologist",      # mental health
    "physician assistant",# healthcare
    "registered nurse",  # healthcare
    "occupational therapist", # health/wellness
]
```

Target cities × taxonomies. Each city that returns 0 for all taxonomies
can be skipped in future cycles.

## Dual-Write Pattern

Always write to BOTH databases:

```python
# people_unified (local socket, successbrian user)
conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian", dbname="people_unified")
psycopg2.extras.execute_values(cur, "INSERT INTO people.people (...) VALUES %s", rows, page_size=500)
conn.commit()

# ecosystem_central (TCP, memory_writer, PGPASSWORD)
env = os.environ.copy(); env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
subprocess.run(["psql","-h","127.0.0.1","-U","memory_writer","-d","ecosystem_central","-c",sql], env=env)
```

## Pipeline Linking

After inserting into `people.people`, link to the pipeline:

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, country)
SELECT p.id, 'oliabo_<city>', 'prospect', p.city, '<ST>', 'US'
FROM people.people p
WHERE p.source IN ('npi_<metro>_<suburb1>','npi_<metro>_<suburb2>')
  AND NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_<city>'
  );
```

## Proven Chicago Results (Jul 12, 2026)
| Suburb | Pop. | Before | After | Gain |
|--------|------|--------|-------|------|
| Joliet | 150K | 0      | 1,586 | 1,586 |
| Aurora | 200K | 7      | 1,699 | 1,692 |
| Elgin  | 110K | 3      | 912   | 909   |
| Cicero | 85K  | 1      | 304   | 303   |
| Waukegan | 90K | 27    | 605   | 578   |

## Script Template (Python + psycopg2)
See `~/.hermes/scripts/chicago-npi-focused.py` for the full working pattern:
- Fetches from NPI API with `urllib.request`
- Dedups against existing `(first_name, last_name)` pairs in `people_unified`
- Batch-inserts with `psycopg2.extras.execute_values(page_size=500)`
- Dual-writes to `ecosystem_central.oliabo_leads` via subprocess psql
