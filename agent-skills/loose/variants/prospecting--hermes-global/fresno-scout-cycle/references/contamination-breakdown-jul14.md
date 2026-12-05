# Cross-City Contamination Detail — Jul 14, 2026

**Cycle timestamp:** 16:04:20 UTC  
**Total contamination:** 1,723 CA records outside metro + 10 out-of-state

## CA Contamination by City (Outside 75-mile radius)

| City | Count |
|------|-------|
| Porterville | 88 |
| Chowchilla | 87 |
| Selma | 61 |
| Corcoran | 54 |
| Los Angeles | 50 |
| Coalinga | 47 |
| Lemoore | 47 |
| Sanger | 46 |
| Reedley | 40 |
| Bakersfield | 40 |
| Kerman | 31 |
| Dinuba | 29 |
| San Francisco | 24 |
| San Jose | 24 |
| Exeter | 24 |

**Total CA contamination:** 1,723 records in cities outside Fresno-Clovis-Madera-Visalia-Tulare-Hanford radius.

## Out-of-State Contamination

| State | Count |
|-------|-------|
| GA | 1 |
| AK | 1 |
| NC | 1 |
| TN | 1 |
| IL | 1 |

## Cleaning Guidance

These CA records are within California but outside the 75-mile Fresno metro radius. They were collected via NPI's loose city filtering. Options:

1. **Leave in place** — Still potentially valuable wellness prospects
2. **Move to correct city scouts** — Requires identifying the correct pipeline owner
3. **Add geo-filter at query time** — Use NPI results with distance verification

```sql
-- Standard contamination audit
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND LOWER(p.city) NOT IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND p.state = 'CA';
```