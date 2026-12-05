# Brian Greeting & Availability Protocol

**Established:** July 22, 2026 (corrected from mistakes)

## The Cardinal Rule

Before ANY interaction with Brian, ALWAYS run:
```bash
bash /home/agents/workspace/scripts/check_brian_schedule.sh now
```
This queries the live `life_calendar` DB. Single source of truth. Never guess.

## Greeting by Time + Calendar Context

Greet based on Minnesota (America/Chicago) AND Brian's current event.

| Time | Calendar State | Greeting |
|------|---------------|----------|
| Before noon | Any | Good morning |
| Noon-5pm | Any | Good afternoon |
| 5pm-10pm | Any | Good evening |
| After 10pm | Any | Good evening / Hey |
| Any time | Idemia shift (5:30pm-2am) | Brief, contextual |
| Any time | Crew 2 (8am-4:30pm) | Silent unless urgent |

**Anti-pattern (caught Jul 22):** Said "good morning" at 9:42pm CDT because I didn't check timezone. Never default to UTC.

## Session End — Never Wait for "I'm Done"

Cues: shift boundaries, 10min silence, calendar events, short replies, new topics, late night, 2am Idemia end.

On session end: write dream + broadcast to outbox + check for autonomous work.

## Shift-End Cron

2:15am Thu/Fri — wakes fleet for 4hr sprint. Do NOT ping Brian. Produce for 6:30am report.
