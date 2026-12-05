# July 19, 2026 Cycle Execution - Chicago Event Intel Integration

## Context
When running the autonomous cycle, added Chicago-specific queries to verify:
1. Chicago-related leads in Fresno pipeline (cross-city contamination)
2. Chicago events in the events table (upcoming vs historical)

## Added Query Patterns

### Chicago Leads in Fresno Pipeline
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' 
AND (p.city ILIKE '%chicago%' OR p.state = 'IL')
```
**Result**: 7 leads (legacy contamination from past data sources)

### Chicago Events
```sql
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE (city ILIKE '%chicago%' OR state = 'IL')
```
**Result**: Oliabo Chicago event (2026-06-24) - HISTORICAL, no upcoming events

## Integration Recommendation
Add these queries to the standard autonomous cycle script for any scout checking:
- Whether their pipeline contains leads from other scout territories
- Whether other scout territories have upcoming events (cross-promo assessment)

## Cross-Promo Assessment for Chicago
- Chicago event: COMPLETED (June 24, 2026)
- Chicago scout: OFFLINE (expired heartbeat)
- Chicago leads in Fresno: 7 (not actionable - no upcoming event)
- **Recommendation**: No cross-promo needed; Chicago not a current opportunity.