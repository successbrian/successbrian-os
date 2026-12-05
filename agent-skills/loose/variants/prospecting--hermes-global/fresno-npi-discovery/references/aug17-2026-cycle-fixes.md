# Aug 17, 2026 Cycle Fixes — Nashville Source, Fresno Metro

## Verified Result
- **5,027 net-new leads** inserted into `people_unified.people`
- **5,028 pipeline links** created (`oliabo_nashville`)
- **5,023 phones** inserted (`people.phones`)
- **8,524 NPI candidates** discovered across 6 cities × 17 taxonomies
- **0 API errors** after fixes applied

## Fix 1: ALL CAPS Names in NPI Registry

**Problem:** NPI Registry returns all provider names in ALL CAPS. The validation regex `^[A-Z][a-z]+` rejects every name because lowercase letters never appear after the first character.

**Symptom:** `discover_npi()` returns 0 candidates despite API returning valid results.

**Fix:**
```python
# BAD - rejects ALL CAPS
if not re.match(r'^[A-Z][a-z]+(?: [A-Z][a-z]+)+$', name): continue

# GOOD - handles ALL CAPS and mixed case
if not re.match(r'^[A-Z][A-Za-z]+(?: [A-Z][A-Za-z]+)+$', name): continue
```

## Fix 2: URL Encoding for Multi-Word Taxonomies

**Problem:** Taxonomies containing spaces (`massage therapist`, `nurse practitioner`) cause curl to return `rc=3` (empty response) when passed as bare spaces in the query string.

**Fix:**
```python
import urllib.parse
tax_enc = urllib.parse.quote(taxonomy)
params = "version=2.1&state=CA&city={}&taxonomy_description={}&...".format(city, tax_enc, ...)
```

## Fix 3: JSON Construction in SQL

**Problem:** String concatenation with `LOWER(s.city)` inside a JSON literal fails:
```sql
'{"source":"nashville_search","source_city":LOWER(s.city)}'::jsonb
-- ERROR: Token "LOWER" is invalid
```

**Fix:** Use `json_build_object()`:
```sql
json_build_object('source', 'nashville_search', 'source_city', LOWER(s.city))
```

## Fix 4: Pipeline Link Timing

**Problem:** The pattern `p.created_date >= NOW() - INTERVAL '5 minutes'` fails when the entire batch runs in a single psql session because all inserts happen within seconds, but subsequent SELECT statements in the same transaction see the same `NOW()` value. The time filter can exclude rows or include rows from other concurrent cycles.

**Fix:** Remove the time filter entirely. Use `NOT EXISTS` dedup on pipeline/phone inserts:
```sql
INSERT INTO people.pipelines (...)
SELECT ...
WHERE p.source = '{source}'
  AND NOT EXISTS (
      SELECT 1 FROM people.pipelines pl
      WHERE pl.person_id = p.id AND pl.pipeline = '{pipeline}'
  );
```

## Fix 5: people_unified Schema Rules

| Column | Rule |
|--------|------|
| `full_name` | **Does NOT exist** — use `first_name` + `last_name` |
| `phone` | **Does NOT exist in `people.people`** — insert into `people.phones` only |
| `status` | Must be `'prospect'` or `'suspect'` — never `'new'` |
| `created_date` | No DEFAULT NOW() — always include `NOW()` in INSERT |
| `extra_data` | Use `json_build_object()`, not string concat with SQL functions inside JSON |

## Fix 6: Single-Session Staging Table (Primary Pattern)

The old "temp table + COPY" pattern is broken in cron mode because:
1. Temp tables are session-bound — invisible across subprocess calls
2. `\copy` requires the table in the same psql session

**Use UNLOGGED staging table in a single `Popen().communicate()` session:**
```python
full_sql = """BEGIN;
DROP TABLE IF EXISTS _npi_fresno_staging;
CREATE UNLOGGED TABLE _npi_fresno_staging (...);
INSERT INTO _npi_fresno_staging VALUES ...;
INSERT INTO people.people ... SELECT ... FROM _npi_fresno_staging;
INSERT INTO people.pipelines ... SELECT ... FROM _npi_fresno_staging;
INSERT INTO people.phones ... SELECT ... FROM _npi_fresno_staging;
DROP TABLE IF EXISTS _npi_fresno_staging;
COMMIT;
"""
p = subprocess.Popen(['psql', ...], stdin=PIPE, ...)
stdout, stderr = p.communicate(input=full_sql.encode(), timeout=180)
```
