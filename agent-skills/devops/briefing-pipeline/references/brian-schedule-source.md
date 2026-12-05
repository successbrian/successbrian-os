# Brian's Schedule — Canonical Source

**Location:** `/home/successbrian/schedule.md`

This file is the single source of truth for Brian's schedule. All agents read this before acting.

## Current Schedule (as of Jul 22, 2026)

### Idemia Crew 2 (Current, started Jun 29, 2026)
| Day     | Hours       | Status                     |
|---------|-------------|----------------------------|
| Monday  | 8am-4:30pm  | Working — autonomous ops   |
| Tuesday | 8am-4:30pm  | Working — autonomous ops   |
| Wednesday | 8am-4:30pm | Working — autonomous ops |
| Thursday | 8am-4:30pm | Working — autonomous ops |
| Friday  | 8am-4:30pm  | Working — autonomous ops   |
| Saturday | OFF        | Flexible / personal        |
| Sunday  | OFF         | Recovery / minimal         |

### During Crew 2 hours (8am-4:30pm)
- No contacting Brian unless urgent (service down, fire, money-critical)
- Autonomous operations: training, scraping, research, curation
- Brian checks in before/after shift

### Outside Crew 2 hours
- Normal communication cadence
- Briefings allowed
- Questions allowed (one at a time)

## Special Events
| Event | When | Notes |
|-------|------|-------|
| Bountiful Harvest meeting | Wednesdays ~10:30am | Regular check-in |
| AOE Mobile gaming | Evenings, typically Tue/Thu | Detected by camera/activity |

## How Agents Should Use This

1. **Read `/home/successbrian/schedule.md` at session start** — always fresh
2. **Check if Brian is currently in Crew 2 hours** — if so, do NOT greet or contact unless urgent
3. **If outside Crew 2 hours**, check if there's a special event or evening work (Idemia, etc.)
4. **Greet based on Minnesota local time** AND schedule context, not just time alone
5. **Schedule may change** — Brian updates the file when projects/shifts change

## Automatic Time Check

A cron job `minnesota-time-check` (job_id: f87387099dc0) runs 6x daily at 4am, 8am, 12pm, 4pm, 8pm, midnight America/Chicago time. The cron output confirms what time it is in Minnesota.

## History
- **Pre-Jun 29, 2026:** Idemia Overnights (7pm-7:30am)
- **Jun 29, 2026:** Switched to Idemia Crew 2 (8am-4:30pm weekdays)
- **Jul 22, 2026:** Schedule.md read and verified as canonical source
