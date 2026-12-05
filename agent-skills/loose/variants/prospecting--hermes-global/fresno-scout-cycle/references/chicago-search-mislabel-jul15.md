# Chicago Search Source Mislabel - Jul 15, 2026 Investigation

## Finding
The `chicago_search` source in the `oliabo_fresno` pipeline is **mislabeled**. 

## Verified Data
| Metric | Result |
|--------|--------|
| Total chicago_search records | 5,089 |
| Illinois (IL) records | 0 |
| California (CA) records | 5,089 (100%) |
| Top cities in this source | Fresno(2,053), Visalia(997), Madera(674), Clovis(635), Hanford(426), Tulare(304) |

## Implication
- **NOT cross-city contamination** - these are legitimate Fresno metro area leads
- Source naming is misleading; likely from a shared NPI data pull
- Do not filter or remove these records for "contamination"

## Query Used
```sql
SELECT p.state, COUNT(*) as cnt
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND p.source = 'chicago_search'
GROUP BY p.state;
```

## Related
See `cross-city-contamination-jul15.md` - the contamination concern was a false alarm; actual Chicago IL records in pipeline = 0.