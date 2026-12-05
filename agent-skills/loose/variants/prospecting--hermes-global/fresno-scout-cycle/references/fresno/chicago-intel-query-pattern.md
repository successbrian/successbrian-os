## Cross-City Event Intel - Chicago Integration Pattern

When checking other scout territories for cross-promo opportunities, use these query patterns:

### Chicago Leads in Pipeline
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' 
AND (p.city ILIKE '%chicago%' OR p.state = 'IL')
```

### Chicago Events
```sql
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE (city ILIKE '%chicago%' OR state = 'IL')
```

### Integration Recommendation
Add `chicago_related_leads` and `chicago_events` fields to the autonomous cycle script report. This enables orchestrators to assess cross-promo opportunities without re-querying.

See `references/fresno/jul19-2026-chicago-intel-integration.md` for full execution notes.