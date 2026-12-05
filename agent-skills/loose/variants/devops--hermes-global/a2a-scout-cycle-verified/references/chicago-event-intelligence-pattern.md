# Chicago Event Intelligence Pattern — Aug 30, 2026 Verification

## Purpose
Standardized pattern for checking Chicago (IL) event landscape during Fresno scout cycles to assess cross-promotion viability.

## Query Pattern

### 1. Check for Same-Day Competitors (Aug 15, 2026)
```sql
-- Check ALL events on target date across ALL cities
SELECT event_name, event_date, city, state, venue, speaker, special_notes
FROM people.events
WHERE event_date = '2026-08-15' AND is_active = true;
```

### 2. Verify Chicago-Specific Events
```sql
-- Check for any Chicago/IL events in date window
SELECT event_name, event_date, city, state, speaker, special_notes
FROM people.events
WHERE (city ILIKE '%chicago%' OR state = 'IL')
  AND event_date >= '2026-08-01'::date
  AND event_date <= '2026-08-31'::date
  AND is_active = true;
```

### 3. Check Registration Tracking Table
```sql
-- public.oliabo_events only contains Dream Big Fresno
SELECT name, event_date, metro, registrations, status
FROM public.oliabo_events
ORDER BY event_date DESC;
```

## Verified Findings (Aug 30, 2026)

| Check | Result |
|-------|--------|
| Same-day competitors (Aug 15) | **YES** — Women's Wellness & Wealth Expo (Atlanta, GA) |
| New Chicago events (post-Jun 24) | **NONE** |
| Historical Chicago event | Jun 24, 2026 only |
| "Dream Big Chicago" event | Does NOT exist |
| Post-Aug-15 events in IL | **NONE** (20 events all GA/virtual) |
| Pipeline IL leads | 0 (100% CA contamination) |
| Cross-promo viability | **NOT VIABLE** |

## Cross-Promo Assessment Protocol

1. **Query YOUR pipeline for target state** (e.g., IL leads in `oliabo_chicago` pipeline)
2. **Query TARGET scout's pipeline** for their state (e.g., GA leads in `oliabo_atlanta` pipeline)
3. **Check for same-day competitor events** in target city
4. **Threshold**: ≥10 wellness/fitness/MLM leads required in target state for viable cross-promo

### Pipeline State Breakdown (Fast Query — No JOIN)
```sql
SELECT state, COUNT(*) FROM people.pipelines
WHERE pipeline = 'oliabo_chicago'
GROUP BY state ORDER BY COUNT(*) DESC;
-- Result: CA: 872,975 | IL: 0
```

## Report Fields for Chicago Intel

Include in every Fresno scout cycle report:
```python
"chicago_event_intel": {
    "hub_status": "active",           # A2A hub reachable
    "il_events": [],                  # New IL events found
    "joe_morton_events": "none",      # Joe Morton speaking events in IL
    "chicago_pipeline_count": "872975", # Total leads in oliabo_chicago
    "historical_event": "Jun 24, 2026", # Last Chicago event
    "cross_promo_viability": "NOT VIABLE — 0 IL leads, same-day Atlanta competitor"
}
```

## Automation Notes
- Run as Phase 3 (Event Calendar) of every Fresno scout cycle
- Uses `people_unified.people.events` table (NOT `people.oliabo_events`)
- Columns: `event_name`, `event_date`, `city`, `state`, `speaker`, `special_notes`, `is_active`
- Fast — completes in <1s via direct query on `people.events`
- Combine with pipeline state breakdown from `people.pipelines` (has state/city columns)

## Related Files
- `a2a-scout-cycle-verified`: `references/aug30-2026-1201-chicago-cycle.md`
- `fresno-cron-execution`: `references/aug30-2026-1201-chicago-cycle.md`