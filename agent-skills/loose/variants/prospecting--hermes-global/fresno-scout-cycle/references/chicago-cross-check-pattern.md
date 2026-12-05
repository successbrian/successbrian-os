## Chicago Event Cross-Check Pattern (Jul 20, 2026)

When checking for cross-city conflicts, the scout cycle must query for **all** relevant markets, including Chicago.

### Query Pattern
```sql
-- Chicago events (same speaker as Fresno)
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE state = 'IL' AND is_active = true
```

### Key Finding
- **Oliabo Chicago**: June 24, 2026 - PAST EVENT (no Aug 15 conflict)
- Both Chicago (Jun 24) and Fresno (Aug 15) feature Joe Morton as COO speaker
- This provides prospecting leverage: "Joe Morton is bringing the same product experience that packed Chicago last month"

### Integration
Add this check to the autonomous cycle script after the Aug 15 event query:
```python
# Chicago event check (same speaker as Fresno)
chi_ev = query_db("SELECT event_name, event_date, city, state FROM people.events WHERE state = 'IL' AND is_active = true")
report["chicago_events_check"] = chi_ev if chi_ev else "none found"
```

### Response Pattern
- If Chicago is PAST (before today): Log as "historical speaker intel" - no conflict
- If Chicago is FUTURE (on/after Aug 15): Log as "cross-promo opportunity" and escalate