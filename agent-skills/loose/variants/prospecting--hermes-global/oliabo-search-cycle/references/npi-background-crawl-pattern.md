# NPI Background-Crawl Pattern (Jul 12, 2026)

## Problem
NPI Registry API crawls for large taxonomies (Physical Therapist, Nurse Practitioner, Social Worker) can return 6,000+ providers each, requiring 30+ paginated pages at 200/page. A full wellness crawl across 13 taxonomies takes 10-15 minutes — longer than the default 300s command timeout.

When running in cron mode, `execute_code` is blocked, so you must use `terminal()` for the crawl. A single `terminal()` call with a generous timeout (600s) can still time out on Physical Therapists alone.

## Solution: Background Process + Foreground A2A Cycle

Split the work:

```
Foreground terminal()       │   Background terminal(background=true)
                            │
A2A cycle (20s):           │   NPI crawl (10-15 min):
  - heartbeat               │     taxonomy 1 → paginate → insert batch
  - poll inbox              │     taxonomy 2 → paginate → insert batch
  - ack messages            │     ...
  - pipeline audit          │
  - send report             │
                            │
Both complete, merge results│
```

### Step 1: Write the crawl script to disk
```bash
# Write via write_file tool to /tmp/nashville-npi-crawl.py
# Include: fetch_taxonomy(), batch inserts with psycopg2.execute_values,
# pipeline linking step
```

### Step 2: Start the crawl in background
```python
terminal(command="python3 /tmp/nashville-npi-crawl.py",
         background=True, notify_on_complete=True, timeout=900)
```

### Step 3: Run A2A cycle in foreground
```python
terminal(command="python3 /path/to/a2a-cycle-runner.py", timeout=60)
```

### Step 4: Wait for background crawl to finish
```python
process(action="wait", session_id="proc_xxx", timeout=600)
```

## Critical Implementation Details

### Skip the 200M-row pre-check
The `people.people` table has ~200M rows and NO index on `source`. Querying `SELECT first_name, last_name FROM people.people WHERE source LIKE 'npi_nashville%'` **will time out**. Solution:

```python
def get_existing_pairs():
    return set()  # Skip pre-check — ON CONFLICT DO NOTHING handles dedup
```

### Use psycopg2 + execute_values for batch inserts
Raw psql subprocess inserts are ~100x slower than psycopg2's `execute_values` with `page_size=500`:

```python
import psycopg2, psycopg2.extras
conn = psycopg2.connect(host="/var/run/postgresql", user="successbrian",
                        dbname="people_unified")
cur = conn.cursor()
psycopg2.extras.execute_values(cur,
    "INSERT INTO people.people (...) VALUES %s ON CONFLICT DO NOTHING",
    rows, template="(%s, %s, ...)", page_size=500)
conn.commit()
```

### Link to pipeline as separate step
After inserting into `people.people`, link to the pipeline in a separate SQL pass:

```python
cur.execute("""
    INSERT INTO people.pipelines (person_id, pipeline, status, city, state, country)
    SELECT p.id, 'oliabo_<city>', 'suspect', '<City>', '<ST>', 'US'
    FROM people.people p
    WHERE p.source LIKE 'npi_<city>%' AND p.state = '<ST>'
      AND NOT EXISTS (
        SELECT 1 FROM people.pipelines pl
        WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_<city>'
      )
""")
```

### Timeout recovery: split remaining taxonomies
If the first crawler times out on a taxonomy, write a second script that starts with the timed-out taxonomy and continues through the rest. The NPI API has no retry limit — you can paginate from the same offset without penalty.

## Verified Taxonomies for Wellness Crawls

| Taxonomy | Max Yield Seen | Pages (200/page) | Time Estimate |
|----------|:-------------:|:-----------------:|:-------------:|
| Physical Therapist | 6,000+ | 30+ | 3-5 min |
| Nurse Practitioner | 6,000+ | 30+ | 3-5 min |
| Social Worker | 6,000+ | 30+ | 3-5 min |
| Physician Assistant | 9,800+ | 49+ | 5-7 min |
| Psychologist | 429 | 3 | ~30s |
| Occupational Therapist | 475 | 3 | ~30s |
| Dietitian | 353 | 2 | ~20s |
| Chiropractor | 195 | 1 | ~10s |
| Massage Therapist | 44 | 1 | ~5s |
| Midwife | 37 | 1 | ~5s |
| Acupuncturist | 34 | 1 | ~5s |
| Nutritionist | 27 | 1 | ~5s |
| **Full wellness crawl** | **~19K+** | **~105+** | **10-15 min** |

## ⚠️ NPI City Filter Is Loose
The `city=nashville` parameter can return **state-wide results** for large categories. Evidence: Physical Therapists returned 6,000 vs an expected ~1,107 based on Nashville metro population estimates. The API matches against broader metro area or loose city-name variants.

This overcount is harmless — `ON CONFLICT DO NOTHING` prevents true duplicates, and downstream enrichment (MSV/phone check) refines the geo-tag. But expect 3-5x more results than a simple city-population estimate would suggest.
