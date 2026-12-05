# Shift-End Fleet Awakening Protocol

**Established:** July 22, 2026
**Purpose:** Brian ends Idemia shift at 2am, sleeps ~5.5h until Crew 2 at 8am. The fleet gets a 4-hour productivity window.

## Cron Schedule

Two cron jobs from Altair's Hermes profile, both fan out to **all** channels:

| Day | Time (CDT) | Cron Expression | Prompt Type |
|-----|------------|-----------------|-------------|
| Thursday | 2:15am | `15 2 * * 4` | "Brian just ended his WEDNESDAY Idemia shift" — standard sprint |
| Friday | 2:15am | `15 2 * * 5` | "Brian just ended his THURSDAY Idemia shift" — last before weekend, wrap up strong |

**Important:** These fire on Idemia shift *end* mornings. Wednesday's shift ends Thursday 2am. Thursday's shift ends Friday 2am. The day naming in the prompt references which *shift* just wrapped, not which morning it is.

## The Prompt Rule

The prompt tells agents:
1. Brian just ended his shift and is heading to sleep
2. He'll be back for Crew 2 at 8am — 4-hour productivity window
3. **WAKE UP** — read bridge, check dreams, pick tasks, execute
4. By 6:30am, deliver an incredible morning report with real results
5. **DO NOT** ask questions, wait for input, or ping Brian during this window
6. Write dreams + broadcast learnings when done

## Why This Exists

Brian gets only 4 hours of sleep between Idemia and Crew 2. The fleet should be productive during this window, not idle. The 2:15am cron is the alarm clock that tells every agent: "Brian is asleep. Work."
