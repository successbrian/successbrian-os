# Dual-Event Table Query — Aug 29, 2026 (Verified)

## Problem

Two event tables exist in `people_unified` with different schemas and different event coverage:

| Table | Columns | Aug 15 Events Found |
|-------|---------|---------------------|
| `public.oliabo_events` (primary) | `id, name, event_date, metro, registrations, status, created_at` | Dream Big Fresno only |
| `people.events` (legacy/fallback) | `event_name, event_date, city, state, pipeline, is_active` | **Both** Dream Big Fresno + Women's Wellness & Wealth Expo (Atlanta) |

**The Atlanta competitor event (Women's Wellness & Wealth Expo & Retreat, Aug 15, Atlanta, GA) is ONLY in `people.events`.**

## Verified Query Pattern

```python
# Primary table (new schema) - may miss competitor events
aug15_primary = psql("people_unified",
    "SELECT name, event_date, metro, registrations, status "
    "FROM public.oliabo_events WHERE event_date = '2026-08-15';")

# Fallback table (legacy schema) - has BOTH events
aug15_events = psql("people_unified",
    "SELECT event_name, event_date, city, state FROM people.events "
    "WHERE event_date = '2026-08-15' ORDER BY city LIMIT 10;")

# Dual-event detection
aug15_str = str(aug15_events)
has_dream_big = "fresno" in aug15_str.lower()
has_atlanta_competitor = "atlanta" in aug15_str.lower() or "women" in aug15_str.lower()
same_day_competitor = has_atlanta_competitor
```

## Results (Aug 29, 2026 22:38 UTC)

| Table | Output |
|-------|--------|
| `public.oliabo_events` | `Dream Big Fresno\|2026-08-15\|fresno\|0\|announced` |
| `people.events` | `Women's Wellness & Wealth Expo & Retreat\|2026-08-15\|Atlanta\|GA`<br>`Dream Big Fresno\|2026-08-15\|Fresno\|CA` |

## Recommendation

**Always query BOTH tables** for event conflict detection. The primary table (`public.oliabo_events`) appears to be a curated/metro-level table that doesn't capture all events, while the legacy `people.events` table has the complete picture including cross-city competitor events on the same date.