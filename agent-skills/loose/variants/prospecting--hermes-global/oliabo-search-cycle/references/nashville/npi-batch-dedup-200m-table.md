# NPI Batch Dedup Against 200M-Row people.people

## Problem

The `people.people` table in `people_unified` has ~200M rows and NO index on `(source, state)` or `(first_name, last_name, city)`. Any `SELECT DISTINCT` query that scans the full table to find existing NPI records times out (confirmed Jul 7, 2026 — 30s timeout exceeded).

## Symptom

```python
# This times out — 200M rows, no index
dedup_sql = """
SELECT DISTINCT LOWER(city) as city_lc, first_name, last_name
FROM people.people
WHERE state = 'TN' AND source LIKE 'npi%'
  AND first_name IS NOT NULL AND last_name IS NOT NULL
"""
# → TimeoutError after 30 seconds
```

When this happens, the NPI crawl script treats EVERY provider as new, creating duplicate `person_id` rows for the same person. Pipeline `ON CONFLICT DO NOTHING` limits damage to pipeline entries (only 55 duplicates in a 18,556-record insert), but the `people.people` table accumulates duplicate name rows that waste space and may confuse enrichment.

## Fix: Join Through `pipelines` Table

The `people.pipelines` table is ~30K rows (scoped to one pipeline) and returns in <1s:

```python
# ✅ Fast dedup — joins through the thin pipelines table
dedup_sql = """
SELECT DISTINCT LOWER(p.city) as city_lc, p.first_name, p.last_name
FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_nashville'
  AND p.source LIKE 'npi%'
  AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
"""
existing = set()
for line in psql_stdout.split('\n'):
    if '|' in line:
        parts = line.split('|')
        existing.add((parts[0].strip().lower(), parts[1].strip(), parts[2].strip()))
```

This works because:
- `pipelines` has an index on `pipeline` (or at least < 30K rows for one pipeline)
- The join on `person_id` uses the PK index of `people.people`
- The `source LIKE 'npi%'` filter is applied AFTER the narrow join, not on the full 200M rows

## Fallback: Skip Dedup Entirely (First-Time Scrape)

If this is the first NPI crawl for a pipeline (pipeline table is empty for that source), skip the dedup:

```python
# Check if any NPI records exist in pipeline
check_sql = "SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_nashville' AND p.source LIKE 'npi%'"
result = psql(check_sql)
if int(result) == 0:
    existing = set()  # empty — nothing to dedup against
```

## Intra-Batch Dedup (Always Do This)

Even when dedup against the DB fails, intra-batch dedup prevents >99% of duplicates within a single crawl:

```python
# Dedup within the batch by (city_lower, first_name, last_name)
seen = set()
deduped = []
for p in new_providers:
    k = (p["city"].lower(), p["fn"], p["ln"])
    if k not in seen:
        seen.add(k)
        deduped.append(p)
```

This catches the case where the same person appears under multiple taxonomy searches (e.g. "physician assistant" and "Physician Assistant, Medical").

## Proven at Scale (Jul 7, 2026)

- 29 cities × 18 taxonomies = 522 API calls
- 18,706 total providers checked
- 18,556 inserted (intra-batch dedup removed 150)
- ~55 duplicate person_id rows from failed DB dedup (pipeline ON CONFLICT handled)
- Insert time: ~3 seconds via `psycopg2.extras.execute_values` with page_size=500

## Preventative: Add Index

If you have DDL access, this index would prevent the timeout entirely:

```sql
CREATE INDEX idx_people_source_state ON people.people (source, state)
WHERE source IS NOT NULL AND state IS NOT NULL;
```

This is a partial index (only rows with non-null source and state) — covers all NPI queries without indexing the full 200M rows.
