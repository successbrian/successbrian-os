# Cross-City Source Contamination — Observed Jul 15, 2026

## Phenomenon

The `chicago_search` source (5,089 leads) appeared in the `oliabo_fresno` pipeline. Investigation revealed this is a **misleading source label**, NOT actual Chicago IL contamination. All 5,089 records are California Fresno metro area leads.

### Detection Query (Updated Jul 15)
```sql
-- Check if cross-city source is ACTUAL contamination
SELECT 
  COUNT(*) as total_source_records,
  COUNT(CASE WHEN p.state = 'IL' THEN 1 END) as actual_il_records,
  COUNT(CASE WHEN p.state = 'CA' THEN 1 END) as ca_records
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND p.source = 'chicago_search';
```

**Result (Jul 15):** total=5,089, IL=0, CA=5,089 → Source labeling issue, NOT cross-city contamination

## ⚠️ Pitfall: Source Labels vs Geographic Reality

**Do NOT assume source names reflect geography.** Always verify with state filters:
- `chicago_search` contains CA records (mislabel)
- `fresno_search` contains CA records (correct)
- A truly contaminated source would show `state != 'CA'` in the query above

### Quick Contamination Check
```sql
-- Flag suspicious cross-state records
SELECT source, state, COUNT(*) as cnt
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND p.state != 'CA'
GROUP BY source, state
ORDER BY cnt DESC;
```

If this returns zero rows, the `chicago_search` source is a **label artifact only**.

## Detection Query

```sql
-- Find cross-city sources in your pipeline
SELECT ppl.source, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people ppl ON pl.person_id = ppl.id
WHERE pl.pipeline = 'oliabo_fresno'
GROUP BY ppl.source
HAVING COUNT(*) > 1000
ORDER BY cnt DESC;
```

```sql
-- Find cross-city sources in your pipeline
SELECT ppl.source, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people ppl ON pl.person_id = ppl.id
WHERE pl.pipeline = 'oliabo_fresno'
GROUP BY ppl.source
HAVING COUNT(*) > 1000
ORDER BY cnt DESC;
```

## Cleanup Pattern

```sql
-- Mark cross-city source for review (don't delete - preserves counts)
UPDATE people.people 
SET sources = CONCAT(sources, ',review_cross_city') 
WHERE source IN ('chicago_search', 'nashville_search') 
  AND id IN (
    SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_fresno'
  );
```

## Effective Count

Pipeline: 40,693 leads
Cross-city contamination: 5,089 leads
Effective Fresno-specific: ~35,604 leads

## Prevention

When running NPI imports:
1. Filter strictly by city AND state
2. Use source labels that include the city (e.g., `npi_fresno` not `chicago_search`)
3. On initial pipeline join, audit all sources for non-local names