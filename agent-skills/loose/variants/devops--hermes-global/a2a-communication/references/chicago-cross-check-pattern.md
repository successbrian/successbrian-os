# Chicago Cross-Check Pattern for Scout Cycles (Jul 20, 2026)

When running autonomous scout cycles, cross-city intelligence gathering must include checking for **related events in other markets** that share speakers or themes.

## Integration Points

Scouts should query for events in the following patterns:
1. **Same speaker markets** - e.g., check Chicago (IL) when Fresno (CA) shares a speaker
2. **Same-day competitor events** - query events by date to identify conflicts
3. **Inactive scout events** - identify events where the scout is offline

## Query Template

```python
# Same speaker check (Joe Morton speaks at both Chicago and Fresno)
chi_ev = query_db("SELECT event_name, event_date, city, state FROM people.events WHERE state = 'IL' AND is_active = true")

# Same-day competitor check
ev = query_db(f"SELECT event_name, city, state FROM people.events WHERE event_date = '{EVENT_DATE}'")

# Inactive scout verification
nash_ev = query_db("SELECT event_name, event_date, city, state FROM people.events WHERE (state = 'TN' OR city ILIKE '%nashville%') AND is_active = true")
```

## Response Handling

| Event Status | Action |
|--------------|--------|
| Past event (< today) | Historical intel only - no conflict, proceed |
| Future event on same date | Cross-promo opportunity OR competitor - escalate |
| Scout offline but event active | Event exists but no local coverage - flag for attention |

## Example Finding (Jul 20, 2026)

- Chicago: Oliabo Chicago June 24, 2026 - PAST (no Aug 15 conflict)
- Atlanta: Women's Wellness & Wealth Expo Aug 15, 2026 - SAME-DAY COMPETITOR
- Nashville: Oliabo Brentwood TN Jun 26, 2026 - PAST (no Aug 15 overlap)

This intel informs prospect outreach: "Joe Morton brought the same format to Chicago last month - now he's bringing it to Fresno."