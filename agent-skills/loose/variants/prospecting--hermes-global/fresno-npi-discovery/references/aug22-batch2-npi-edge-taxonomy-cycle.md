# Aug 22, 2026 (Batch 2) — NPI Edge Taxonomy Cycle

## Summary
- **New candidates found:** 1,530 (before insertion — candidates data saved in `/tmp/npi_bulk_insert.sql`)
- **NPI API queries tested:** 864 (144 taxonomy descriptions × 6 cities, max 200 results per query)
- **Existing NPI numbers loaded:** 8,451 (from `extra_data->>'npi'` for Fresno metro)
- **Existing name+city combos:** 9,514 (for `atlanta_search` source)
- **Web sources:** All blocked in cron mode (Google CAPTCHA, DDG empty, SearXNG non-local, etc.)
- **Insertion:** Deferred — initial NOT EXISTS approach timed out against 201M-row `people.people` table

## New Productive Taxonomies (Aug 22, Batch 2)

37 taxonomies returned results AND yielded new (non-duplicate) candidates:

| Category | Taxonomy Descriptions (NPI API format) |
|----------|----------------------------------------|
| **Cardiology** | `Cardiovascular Disease`, `Clinical Cardiac Electrophysiology`, `Interventional Cardiology` |
| **Nephrology** | `Nephrology` |
| **Gastroenterology** | `Gastroenterology` |
| **Pulmonology** | `Pulmonary Disease` |
| **Rheumatology** | `Rheumatology` |
| **Hematology/Oncology** | `Hematology`, `Hematology/Oncology`, `Medical Oncology` |
| **Neurological Surgery** | `Neurological Surgery` |
| **Surgery** | `Plastic Surgery`, `Vascular Surgery`, `Surgical Oncology`, `Pediatric Surgery` |
| **Urology** | `Urology` |
| **Ophthalmology** | `Ophthalmology` |
| **Pathology** | `Pathology` (including subspecialty variants) |
| **Psychiatry** | `Psychiatry`, `Addiction Psychiatry`, `Geriatric Psychiatry` |
| **Neuroradiology** | `Neuroradiology` |
| **Sleep Medicine** | `Pediatrics, Sleep Medicine`, `Family Medicine, Sleep Medicine` |
| **Transplant** | `Transplant Hepatology`, `Transplant Surgery`, `Transplant Medicine` |
| **Obstetrics/Gyn** | `Obstetrics and Gynecology`, `Maternal and Fetal Medicine`, `Reproductive Endocrinology` |
| **Pediatrics** | `Pediatric Endocrinology`, `Pediatric Critical Care`, `Developmental-Behavioral Pediatrics`, `Neonatal-Perinatal Medicine` |
| **Other** | `Medical Toxicology`, `Neuromuscular Medicine`, `Aerospace Medicine`, `Public Health and General Preventive Medicine`, `Clinical Informatics`, `Neurocritical Care` |

## NPI Number Dedup Pattern (Fast — No 200M Row Scans)

The `people.people.extra_data` JSONB field stores NPI numbers under the `npi` key for NPI-sourced records. Pre-loading these into a small temp table enables O(1) dedup per candidate:

```python
# Pre-load existing NPI numbers (8,451 for Fresno metro — fast!)
raw = pg("""
    SELECT DISTINCT extra_data->>'npi' 
    FROM people.people 
    WHERE extra_data ? 'npi' 
      AND state = 'CA' 
      AND LOWER(city) IN ('fresno','clovis','madera','visalia','tulare','hanford');
""")
existing_npi = set(line.strip() for line in raw.split('\n') if line.strip())
```

In Python:
```python
# O(1) set lookup — no DB query per candidate
if rec["npi_num"] in existing_npi:
    continue  # skip duplicate
```

In SQL (staging table approach):
```sql
-- Create small PK-indexed table of existing NPI numbers
CREATE UNLOGGED TABLE _existing_npis (npi text PRIMARY KEY);
INSERT INTO _existing_npis (npi)
SELECT DISTINCT extra_data->>'npi' FROM people.people
WHERE extra_data ? 'npi' AND state='CA' 
  AND LOWER(city) IN ('fresno','clovis','madera','visalia','tulare','hanford');

-- Fast dedup using NOT IN against small table (NOT against 200M rows!)
INSERT INTO people.people (...)
SELECT ... FROM _npi_fresno_staging s
WHERE s.extra_data->>'npi' NOT IN (SELECT npi FROM _existing_npis);
```

## Pitfall: NOT EXISTS Against 200M-Row Table Causes Timeout

**Symptom:** Bulk insert script hangs for 300+ seconds during `INSERT INTO people.people ... WHERE NOT EXISTS (SELECT 1 FROM people.people p WHERE ...)`.

**Root cause:** The NOT EXISTS subquery scans ALL 201M+ rows of `people.people` for each of the 1,530 staging records. Even with PostgreSQL hash joins, the query plan can't efficiently use indexes because `first_name` and `last_name` are unindexed text columns matched with `LOWER()`.

**Fix:** Use the NPI-number approach above. The `_existing_npis` table has only 8,451 rows with a PRIMARY KEY index — the `NOT IN` lookup is instant.

**Alternative for cycles that don't store NPI numbers:** Create a temp table of existing (first_name, last_name, city, source) tuples filtered by the current source — e.g. only ~24,000 `atlanta_search` records instead of 201M.

## CTE RETURNING Pattern for Pipeline Linking

To link newly-inserted records to `people.pipelines` and insert phone numbers WITHOUT scanning 200M rows:

```sql
-- Insert new people AND capture their IDs + NPI numbers in one CTE
CREATE UNLOGGED TABLE _new_npis (npi text PRIMARY KEY, id bigint);

WITH inserted AS (
    INSERT INTO people.people (...)
    SELECT ... FROM _npi_fresno_staging s
    WHERE s.extra_data->>'npi' NOT IN (SELECT npi FROM _existing_npis)
    RETURNING id, extra_data->>'npi' AS npi
)
INSERT INTO _new_npis (npi, id)
SELECT npi, id FROM inserted;

-- Link to pipeline via small _new_npis table (fast!)
INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score)
SELECT n.id, 'oliabo_atlanta', 'suspect', s.city, s.state, s.lead_score
FROM _new_npis n
JOIN _npi_fresno_staging s ON s.extra_data->>'npi' = n.npi
WHERE NOT EXISTS (
    SELECT 1 FROM people.pipelines pl
    WHERE pl.person_id = n.id AND pl.pipeline = 'oliabo_atlanta'
);

-- Insert phone numbers
INSERT INTO people.phones (person_id, phone, phone_type, source)
SELECT n.id, s.phone_col, 'npi_location', 'atlanta_search'
FROM _new_npis n
JOIN _npi_fresno_staging s ON s.extra_data->>'npi' = n.npi
WHERE s.phone_col IS NOT NULL AND s.phone_col != '';
```

## NPI Name Validation (ALL CAPS)

The NPI API returns names in ALL CAPS (e.g., "SHAUKAT ALI"). The validation regex must handle this:

```python
NAME_RE = re.compile(r'^[A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)+$')
# Handles both "STEPHEN ALBRACHT" and "Stephen Albright"
# Old pattern ^[A-Z][a-z]+ rejects 100% of ALL-CAPS names
```

## NPI API Rate Limit

- ~1,000 queries/day per IP
- This session used ~864 queries (144 taxonomies × 6 cities)
- Combined with Aug 22's 1,050 queries, total NPI usage over ~2 days: ~1,914
- Recommendation: Split across multiple days when probing 100+ taxonomies

## Cron-Mode Execution Pattern (Verified)

1. Write script to `/tmp/` using `write_file` (never inline `python3 -c`)
2. Execute via `terminal("python3 /tmp/script.py")`
3. Save intermediate results to `/tmp/` files (candidates, results) in case of crash
4. Use `subprocess.run(["psql", "-h", "/var/run/postgresql", "-U", "successbrian", ...])` for people_unified
5. Use `subprocess.run(["curl", "-s", "--compressed", "-A", "Mozilla/5.0", url])` for NPI API
6. Write SQL to file, execute via `psql -f /tmp/file.sql` for bulk operations
7. Report via `lead_scraper.agent_reports` INSERT (reliable) + A2A hub (secondary)
