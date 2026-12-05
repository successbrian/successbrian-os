# Fresno PostgreSQL Access — Verified July 19, 2026

## Working Connection Pattern

```bash
psql -U successbrian -d people_unified -t -A -F "," -c "SQL HERE"
```

## Table References Verified

| Table | Query Pattern |
|-------|---------------|
| `people.pipelines` | `SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno'` |
| `people.people` | `SELECT p.first_name, p.last_name, p.city, p.state FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno'` |
| `people.events` | `SELECT event_name, city, state, venue FROM people.events WHERE event_date = '2026-08-15'` |

## Format Notes

- `-t -A` = tuples only, unaligned (clean CSV output)
- `-F ","` = comma separator for easy parsing
- Use `UPPER(p.state) = 'CA'` for CA-only filtering to avoid contamination inflation

## Cross-Promo Query (Competitor State Records)

```sql
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND UPPER(p.state) IN ('GA', 'TX', 'TN', 'FL', 'OH', 'CO', 'SD', 'PA');
```

Returns: Kasey Swafford-Forrest (Clovis, GA, Registered Nurse) - target for cross-promo messaging.