# Crew 2 Schedule Update Procedure (2026-09-02)

## Context
On 2026-09-02, Brian indicated a potential change to his Crew 2 schedule from 7:30am-4:00pm to 7:00am-3:30pm, starting Tuesday 2026-09-08, to align with his Idemia shifts and improve buffer time for bus commute.

## Steps Taken
1. Verified current Crew 2 weekday events in the calendar:
   ```sql
   SELECT id, title, start_at, end_at
   FROM calendar.events
   WHERE title ILIKE 'Crew 2 (%'
     AND start_at >= '2026-09-08'
     AND extract(dow from start_at) BETWEEN 1 AND 5
   ORDER BY start_at;
   ```

2. Updated the start and end times by subtracting 30 minutes for all Crew 2 weekday events from 2026-09-08 onward:
   ```sql
   UPDATE calendar.events
   SET start_at = start_at - interval '30 minutes',
       end_at = end_at - interval '30 minutes'
   WHERE title ILIKE 'Crew 2 (%'
     AND start_at >= '2026-09-08'
     AND extract(dow from start_at) BETWEEN 1 AND 5;
   ```

3. Verified the update for a sample date (2026-09-08):
   ```sql
   SELECT id, title, start_at::time, end_at::time
   FROM calendar.events
   WHERE start_at::date = '2026-09-08'
     AND title ILIKE '%crew 2%';
   ```
   Result: `Crew 2 (Tuesday) | 07:00:00 | 15:30:00`

## Notes
- The schedule change aligns all Crew 2 weekdays (Mon-Fri) to 7:00am-3:30pm.
- Saturday Crew 2 was already at 7:00am-3:30pm, so no change needed.
- Sunday Crew 2 remains off.
- The change was made after confirming with Brian that the earlier bus pickup (5:15am from Chaska) provides adequate buffer.
- This update assumes the change is permanent starting 2026-09-08. If a different start date is intended, adjust the WHERE clause accordingly.

## References
- The calendar schema is defined in `references/schema.sql` (within this skill).
- The effective day view is `calendar.effective_day`.