# Other Scout Territory Intel - Cross-Promo Assessment Pattern

When running autonomous cycles, check other scout territories for:
1. Leads within your pipeline (contamination from other regions)
2. Upcoming events in other territories (cross-promo opportunities)

## Query Patterns by Territory

### Chicago (IL) - Completed Event Scout
```sql
-- Chicago leads in your pipeline
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = '<your-pipeline>' 
AND (p.city ILIKE '%chicago%' OR p.state = 'IL')

-- Chicago events (upcoming or historical)
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE (city ILIKE '%chicago%' OR state = 'IL')
```

### Atlanta (GA) - Competitor Event Scout
```sql
-- GA wellness/MLM leads in your pipeline (cross-promo threshold)
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = '<your-pipeline>' 
AND UPPER(p.state) = 'GA'
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' 
     OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%' 
     OR p.occupation ILIKE '%mlm%')
```

### Nashville (TN) - Offline Scout
```sql
-- TN leads in your pipeline
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = '<your-pipeline>' AND UPPER(p.state) = 'TN'

-- Nashville events on target date
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE (city ILIKE '%nashville%' OR state = 'TN')
AND event_date = '<target-date>'
```

## Cross-Promo Threshold Rule
Only initiate cross-promo when:
- Contaminated state has ≥10 wellness/fitness/MLM leads
- ≥50% email coverage for those leads
- Target scout has an upcoming event (not completed/historical)

See `references/fresno/jul19-2026-chicago-intel-integration.md` for Chicago-specific execution notes.