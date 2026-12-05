# People.Unified Query Patterns for the 200M+ Row People Table

## The Problem

`people.people` has ~201M rows as of Jul 2026. Queries that don't use indexed columns aggressively will time out at 30-60s.

## The Solution: Range Scans for Prefix Matching

When you need to filter by source prefix, **do NOT use `LIKE`** — it doesn't use the btree index on `source` efficiently:

```sql
-- ❌ TIMES OUT: LIKE with leading prefix requires full scan of matching prefix
SELECT source, COUNT(*) FROM people.people 
WHERE state = 'GA' AND source LIKE 'npi%' 
GROUP BY source;

-- ✅ FAST (~2s): range scan uses btree index on source
SELECT source, COUNT(*) FROM people.people 
WHERE source >= 'npi' AND source < 'npj'
GROUP BY source;
```

The range scan pattern works because:
- Btree indexes support range scans natively
- `source >= 'npi' AND source < 'npj'` is equivalent to `source LIKE 'npi%'` (everything starting with 'npi')
- The upper bound (`'npj'`) is the next character after `'i'` — any prefix can be converted this way

## Prefix-to-Range Conversion Table

| LIKE Pattern | Range Equivalent |
|---|---|
| `LIKE 'npi%'` | `source >= 'npi' AND source < 'npj'` |
| `LIKE 'atlanta%'` | `source >= 'atlanta' AND source < 'atlantb'` |
| `LIKE 'searxng_atlanta%'` | `source >= 'searxng_atlanta' AND source < 'searxng_atlantb'` |
| `LIKE 'chicago%'` | `source >= 'chicago' AND source < 'chicagh'` |

## Composing with Other Indexed Columns

The range scan also composes well with other indexed columns:

```sql
-- Fast: source range + state filter (both indexed)
SELECT source, COUNT(*) FROM people.people 
WHERE source >= 'npi' AND source < 'npj' AND state = 'GA'
GROUP BY source;

-- Fast: source range + city (lower(city) indexed)
SELECT source, COUNT(*) FROM people.people 
WHERE source >= 'atlanta' AND source < 'atlantb' 
  AND lower(city) = 'atlanta'
GROUP BY source;
```

## Confirmed Working Indexes

From `pg_indexes` (verified Jul 2026):
- `people_new_source_idx` ON people.people USING btree (source) — range scans work
- `people_new_state_idx` ON people.people USING btree (state) — equality filters work
- `people_new_city_idx` ON people.people USING btree (city) — equality filters work (case-sensitive)
- `idx_people_city_lower` ON people.people USING btree (lower(city)) — use `lower(city) = 'atlanta'`
- `people_new_last_name_first_name_idx` ON people.people USING btree (last_name, first_name)
- `idx_people_name_state` ON people.people USING btree (first_name, last_name, state)
- `tags` indexes (GIN) — array containment (use `'geo:atlanta_25mi' = ANY(tags)`)

## Pattern: Counting by Source Prefix

```sql
-- Get all NPI-related sources for Georgia with counts
SELECT source, COUNT(*) FROM people.people 
WHERE source >= 'npi' AND source < 'npj' AND state = 'GA'
GROUP BY source 
ORDER BY source;
```

This ran in ~5s on 200M+ rows (Jul 2026) vs `LIKE` which timed out at 60s.

## Pattern: Finding Distinct Cities for a Source

```sql
SELECT DISTINCT city FROM people.people
WHERE source >= 'npi' AND source < 'npj' AND state = 'GA'
ORDER BY city;
```

## Pattern: Pipeline Join with People (Avoid!)

JOINs between `people.pipelines` and `people.people` on `person_id` cause full table scans on 200M+ rows. Use these alternatives:

```sql
-- Preferred: start from pipelines (which is smaller, ~400K for atlanta)
SELECT pl.status, COUNT(*) 
FROM people.pipelines pl 
WHERE pl.pipeline = 'oliabo_atlanta'
GROUP BY pl.status;

-- Then join back if needed for specific people, but filter first
SELECT p.first_name, p.last_name, p.primary_email
FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta' 
  AND pl.status = 'suspect'
  AND p.primary_email IS NOT NULL AND p.primary_email != ''
LIMIT 20;
```
