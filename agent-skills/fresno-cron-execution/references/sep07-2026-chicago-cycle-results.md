# Chicago Search Cycle Results — Sep 07, 2026

## Agent
`oliabo-chicago` | Profile: oliabo-chicago | Cron mode

## Pipeline Metrics
| Metric | Count |
|--------|-------|
| `oliabo_chicago` pipeline total | 1,003,761 |
| Fresno metro (6 cities) | 903,793 |
| Non-CA leads | 0 |
| Orphans found (chicago_search) | 11 |
| Garbage filtered | 5 |
| Real people linked | 6 |
| Net-new from discovery | 0 |

## Discovery Sources — All Saturated
- **NPI Registry API**: 0 new across all 6 cities × all taxonomies
- **Wellness.com**: 0 new (JSON-LD extraction saturated)
- **Meetup.com**: 0 new (names already in DB)
- **Blue Moon Yoga**: 0 new (instructor names already in DB)
- **massagetherapyfresno.com**: 0 new
- **findyourtrainer.com**: 0 new
- **HealthProfs.com**: 0 new

## Orphan Reconciliation Details
Query: `SELECT p.id FROM people.people p WHERE p.state='CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford') AND p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline='oliabo_chicago') LIMIT 20;`

Found 11 orphan records. Filtered 5 garbage:
- `Fresno,` (first_name=Fresno,, last_name=USA)
- `Fresno` (first_name=Fresno, last_name=USA)
- `Connect.With.Nic` (first_name=Connect.With.Nic, last_name=Coach)
- `FSA` (first_name=FSA, last_name=HSA)
- `Fresno Coaching` (first_name=Fresno, last_name=Coaching)

Linked 6 real people:
- Rue Kausin
- Jasmine Frierson
- Karessa Cordero
- Darlyn Cuyuch
- Cheryl Egan
- Rebecca Gary

Insert query:
```sql
INSERT INTO people.pipelines (person_id, pipeline, status, date_entered, created_at, updated_at, entry_method, lead_score, city, state, country)
SELECT p.id, 'oliabo_chicago', 'suspect', NOW(), NOW(), NOW(), 'chicago_search_orphan_reconciliation', 50, p.city, p.state, 'US'
FROM people.people p
WHERE p.state = 'CA'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_chicago')
  AND p.first_name NOT IN ('Fresno', 'FSA', 'Connect.With.Nic')
  AND p.last_name NOT IN ('USA', 'Coach', 'HSA', 'Coaching')
  AND LENGTH(p.first_name) >= 2
  AND LENGTH(p.last_name) >= 2
ON CONFLICT DO NOTHING;
```

Result: `INSERT 0 6`

## Delivery
- **A2A hub**: ✅ `message/send` to `altair` — `sent=true`, `delivery=queue`
- **agent_reports**: ✅ INSERT 0 1 via `memory_writer` TCP (127.0.0.1)

## Garbage Filtering Pattern
```sql
AND p.first_name NOT IN ('Fresno', 'FSA', 'Connect.With.Nic')
AND p.last_name NOT IN ('USA', 'Coach', 'HSA', 'Coaching')
AND LENGTH(p.first_name) >= 2
AND LENGTH(p.last_name) >= 2
```

## Conclusion
All automated discovery sources are fully exhausted for Fresno metro. Orphan reconciliation is the only reliable incremental path, but requires aggressive garbage filtering to avoid linking non-person records.

