# Cross-City Event Conflict Check (Jul 14, 2026)

## Purpose
When prospecting for an event, competitors hosting events on the SAME DATE in OTHER cities can affect messaging strategy. Prospects may need to choose which event to attend, or may be interested in both.

## Query Pattern

```sql
SELECT COUNT(*), STRING_AGG(DISTINCT city, ', ' ORDER BY city)
FROM people.events 
WHERE event_date = '2026-08-15';
```

## Fresno Case (Jul 14, 2026 Finding)

For Dream Big Fresno (Aug 15, 2026):
- Result: 2 events in Atlanta, Fresno
- Atlanta competitor: Women's Wellness & Wealth Expo & Retreat
- Same messaging day affects cross-promotion strategy

## Inclusion in Cycle Reports

Add to Phase 4 report output:
```python
aug15_events = pg_unix("SELECT COUNT(*), STRING_AGG(DISTINCT city, ', ') FROM people.events WHERE event_date = '2026-08-15';")
reports.append(f"Aug 15 conflicts: {aug15_events}")
```

## Strategy Impact

When a same-day competitor exists:
1. Flag in A2A reports to orchestrators
2. Consider messaging differentiation (location-specific language)
3. Be aware prospects may delay decisions pending choice