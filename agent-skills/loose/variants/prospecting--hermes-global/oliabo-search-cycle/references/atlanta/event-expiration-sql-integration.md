# Event Expiration SQL — Cycle Script Integration

## Background

The `people.events` table stores all events for the Atlanta pipeline. When an event's `event_date` passes, its `is_active` flag remains `TRUE` — events are never automatically marked inactive. Over time this clogs the active events list with expired entries.

## SQL Command

Run this at the start of every search cycle, before pipeline status queries:

```sql
UPDATE people.events 
SET is_active = FALSE 
WHERE pipeline = 'oliabo_atlanta' 
  AND event_date < CURRENT_DATE 
  AND is_active = TRUE;
```

**Verified:** This works correctly even at 406K+ pipeline rows (events table is small, < 20 rows).

## 2026-07-10 Result

Ran against `oliabo_atlanta` pipeline events — marked 1 event inactive:
- **Oliabo Roswell GA** (June 27) → is_active: FALSE

## Integration into Cycle Script

Add this as step 1b in `a2a-atlanta-cycle.py`, between the A2A hub operations and the pipeline status queries:

```python
# ── Step 1b: Expire past events ──
pg_safe(
    "UPDATE people.events SET is_active = FALSE "
    "WHERE pipeline = 'oliabo_atlanta' "
    "AND event_date < CURRENT_DATE AND is_active = TRUE;",
    "expire_events", 5
)
```

This is already documented as a "recommended fix" in `references/pipeline-health-signals.md` but was never integrated into the running script.
