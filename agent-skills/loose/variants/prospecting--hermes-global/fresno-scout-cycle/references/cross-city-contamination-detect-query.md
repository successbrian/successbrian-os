# Cross-City Contamination Detection - Verified Query (July 14, 2026)

## Detection Query

```sql
SELECT source, COUNT(*) as cnt 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND source ILIKE '%chicago%'
GROUP BY source;
```

## Results (Jul 14, 2026)

| Source | Count |
|--------|-------|
| npi_chicago | 3 |

## Remediation

Minimal contamination found (3 leads). If higher, run cleanup:

```sql
UPDATE people.people 
SET source = 'fresno_search', last_processed_by = 'fresno_scout_relabel' 
WHERE source = 'chicago_search' 
AND state = 'CA' 
AND city IN ('Fresno', 'Visalia', 'Madera', 'Clovis', 'Hanford', 'Tulare', 'Porterville', 'Corcoran', 'Chowchilla', 'Lemoore', 'Coalinga', 'Selma', 'Sanger', 'Exeter', 'Reedley');
```

## Frequency

Run contamination check in every scout cycle — other scouts' pipeline inserts can leak into your designated pipeline.