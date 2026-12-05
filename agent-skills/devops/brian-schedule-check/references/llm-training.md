# Life Calendar Reference — K11-Alpha PostgreSQL

## Connection

Host: localhost (peer auth via socket, /var/run/postgresql)
DB: postgres
Schema: life_calendar
User: successbrian

## Key Tables

**life_calendar.events**
- title (text) — e.g. "Idemia Shift (Wednesday)"
- start_time (timestamptz) — in America/Chicago timezone
- end_time (timestamptz)
- day_of_week (text) — e.g. "Wednesday"

## Helper Function

```sql
SELECT * FROM life_calendar.is_busy();
```
Returns whether Brian is currently in an event.

## Wrapper Script

`bash /home/agents/workspace/scripts/check_brian_schedule.sh now|today|tomorrow|week|is-available`

## Schedule Summary (as of Jul 2026)

| Day | 08:00-16:30 | 17:30-02:00 |
|-----|-----------|-------------|
| Mon-Fri | Crew 2 | Idemia Shift |
| Sat-Sun | OFF | OFF |

## Coordination

Other agents (Meghan Alpha, Lyra, Oliabo) write to `altair` schema tables:
- `altair.knowledge_bridge` — inter-agent messages
- `altair.agent_dreams` — session summaries
- `altair.question_engine` — unanswered questions
- `altair.subscription_list` — dream subscriptions

Check these tables at session startup alongside life_calendar.
