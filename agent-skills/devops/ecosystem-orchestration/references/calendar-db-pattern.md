# Calendar-as-Database Pattern

Established Jul 30, 2026. Replaced the old `check_brian_schedule.sh` script that queried `life_calendar` on K11 (now unreachable).

## Schema

```
calendar.systems     — independent job systems (crew2, idemia)
calendar.blocks      — default weekly schedule per system
calendar.overrides   — date-specific exceptions (holiday, sick, overtime)
calendar.effective_day — view merging defaults + overrides, 90-day horizon
```

## Key Design Principle: No Conflation

Crew 2 and Idemia are separate `calendar.systems` rows. They share a schema but never imply a relationship. A holiday override for Crew 2 does not touch Idemia, and vice versa. Brian was explicit: "do NOT conflate them."

## Override Types

- **Cancel:** `cancelled = TRUE` — shift doesn't happen that day
- **Modify:** change start_time/end_time on an existing block
- **Add:** insert time on a day with no default block (e.g., Idemia overtime on a Monday)
- **Reason:** always populated — "Holiday", "Family Event", "Overtime", "Sick"

## Usage in Pre-Flight

```sql
SELECT date, system, start_time, end_time, status, label
FROM calendar.effective_day
WHERE date = CURRENT_DATE
AND system = 'crew2';
```

## Integration with Agent Modes

- Crew 2 active → SBOS runs autonomous sprint mode (Brian can't chat)
- Idemia active → SBOS runs autonomous sprint mode (Brian is working)
- Neither active → Brian may be available for interactive sessions
