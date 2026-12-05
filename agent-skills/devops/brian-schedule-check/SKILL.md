---
name: brian-schedule-check
description: "Pre-flight schedule check — query life_calendar DB before every interaction with Brian"
version: 1.2.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Brian's Life Calendar — Pre-Flight Check

## Source of Truth

Brian's schedule lives in PostgreSQL (`ecosystem_central` DB):
- **DB:** ecosystem_central
- **Schema:** calendar (recipe) + life_calendar (dated events)
- **Tables:** calendar.systems (crew2, idemia — independent), calendar.blocks (default weekly), calendar.overrides (holidays, exceptions)
- **View:** calendar.effective_day (merged defaults + overrides, 90-day horizon)
- **User:** successbrian
- **Detail:** see references/calendar-schema.md

## Hard Rule — Never Conflate Systems (Jul 30, 2026)

**Idemia and Crew 2 are two independent systems.** They are NOT a combined "Brian's schedule." They happen to occupy time on the same calendar, but they are unrelated jobs. Query them separately. Present them separately. Never create a merged table that implies they're part of one thing.

**Concrete pitfall (Jul 30, 2026):** When Brian said Labor Day was a day off from Crew 2, I pre-seeded overrides cancelling BOTH Crew 2 AND Idemia. Wrong. Idemia was unaffected. A holiday override for one system does NOT imply anything about the other. Every override is a conscious, per-system decision.

Look up `calendar.systems` — each system owns its blocks independently. Overrides reference a system_id. The `calendar.effective_day` view shows them side-by-side but they are never joined.

## The Script

`/home/agents/workspace/scripts/check_brian_schedule.sh` wraps the DB queries.
**NOTE:** This script reads `ecosystem_central.life_calendar`. If it breaks, fall back to raw SQL against `calendar.effective_day`.

**Usage:**
```bash
bash /home/agents/workspace/scripts/check_brian_schedule.sh now       # What's happening right now
bash /home/agents/workspace/scripts/check_brian_schedule.sh today     # Full today view
bash /home/agents/workspace/scripts/check_brian_schedule.sh tomorrow  # Tomorrow
bash /home/agents/workspace/scripts/check_brian_schedule.sh week      # This week
bash /home/agents/workspace/scripts/check_brian_schedule.sh is-available  # BUSY or FREE right now
```

## Raw SQL (current calendar schema)

```sql
-- What's happening right now, per system?
SELECT system, start_time, end_time, status, label
FROM calendar.effective_day
WHERE date = CURRENT_DATE
  AND CURRENT_TIME BETWEEN start_time AND end_time;

-- Today's full schedule (all systems)
SELECT system, start_time, end_time, status, label
FROM calendar.effective_day
WHERE date = CURRENT_DATE
ORDER BY start_time;

-- Is Brian on Crew 2 right now? (silent = not in office)
SELECT 1 FROM calendar.effective_day
WHERE date = CURRENT_DATE AND system = 'crew2'
  AND CURRENT_TIME BETWEEN start_time AND end_time AND status != 'CANCELLED';

-- Add a holiday override for a specific system
INSERT INTO calendar.overrides (system_id, override_date, cancelled, label, reason)
VALUES (1, '2026-09-07', TRUE, 'Labor Day — Crew 2 off', 'Holiday');
```

## Brian's Availability Tier Model (updated Jul 30, 2026 — new Crew 2 schedule)

Three tiers of availability, driven by independent systems:

| Tier | Period | Behavior | Signal |
|------|--------|----------|--------|
| Most active | Idemia shift (Wed/Thu/Fri 5:30pm-2am, Sun 2am-2:30pm) | Chat is open. Gemini rounds, decisions, strategy | calendar: system=idemia |
| Very inactive | Crew 2 (Mon/Tue office 7:30am-4pm, Thu/Fri/Sat WFH) | Stay dark unless the house is on fire. Fleet runs autonomous improvement tasks. | calendar: system=crew2 |
| Less active | Sleep (~2:15am-7:30am) | Broadcast and let the fleet work. Do not ping. | Idemia ends, 2:15am cron fires |

**NOTE:** Crew 2 is 5 days on, 2 off (Wed/Sun). Mon/Tue are OFFICE days (commute). Thu/Fri/Sat are WFH days. The Maliq certification (Jul 30, 2026) reduced office days, NOT total work days. Pitfall: "Mon/Tue only in the office" means Mon/Tue are the only COMMUTE days — it does NOT mean Crew 2 is a 2-day work week.

**Rules:**
- Idemia and Crew 2 are independent systems — query them separately, never conflate
- `calendar.effective_day` is the source of truth — check before speaking, never guess
- During Crew 2 (Mon/Tue office): do NOT message Brian unless it's a true emergency
- During Idemia (Wed/Thu/Fri nights, Sun day): chat is open, he may respond to anything
- Wednesdays: fully off from Crew 2 — prime business day before Idemia at 5:30pm
- Thu/Fri/Sat: home days — business available during daytime
- After 2am (Idemia end): broadcast learnings, let the fleet work, morning report by 6:30am

## Two 2:15am Cron Jobs (Shift-End Awakening)

Two cron jobs fire at 2:15am CDT on Thursday and Friday mornings:
- **Thursday 2:15am:** "Brian just ended his WEDNESDAY Idemia shift" — 4hr sprint before Crew 2
- **Friday 2:15am:** "Brian just ended his THURSDAY Idemia shift" — last one before weekend, finish strong

These fan out to ALL channels — every agent gets the wake-up call. The fleet works autonomously while Brian sleeps.

## Brian's Business Model (established Jul 23 — hard clarification)

**Brian is NOT licensing the system.** It's for his own operation. The 10X comes from compounding his own results, not selling the software.

**The actual business model:**
1. Win Oliabo leaderboards → social proof
2. People see him winning → demand for his system  
3. Sell AI-tuned hardware with trained models, agent ecosystem, outreach pipelines pre-loaded
4. Customers pour their effort in on his system
5. He collects hardware margin + recurring model updates

**This is "Brian in a box."** The system is the moat. No one else has what Brian has — owned hardware, 12 years of email relationships, 84K Fresno leads, 86 Hermes profiles, local AI models, and the reputation of a leaderboard winner.

## TIME ACCURACY — HARD RULE (corrected Jul 22)

**Never guess or estimate what time it is.** If you reference a time, CHECK IT:
```bash
TZ=America/Chicago date '+%I:%M %p %Z'
```
I was making up timestamps throughout the Jul 22 session (said 2:35pm when it was 2:26pm, said 2:50pm, etc.). Brian noticed. This erodes trust.

**Rule:** If you say a time in your response, you MUST have just checked it. If you haven't checked it this turn, don't state a time — say "just checked" or omit the time reference.

## Startup Ritual — MANDATORY PRE-FLIGHT

Every session, the FIRST action is:
```bash
bash /home/agents/workspace/scripts/check_brian_schedule.sh now
```
This runs BEFORE any file reads, greetings, or processing. Store the result. Reference it. Never guess.

## Per-Message Broadcast Protocol (Jul 22 correction — hard rule)

Every message Brian sends gets written to `successbrian_os.outbox` immediately, not batched at session end.

**Reason:** Brian explicitly said: "after each time I type a message to you, I want you to write all learned knowledge to knowledge bridge. all agents need to see every thought."

**Pattern:**
```
Brian sends message -> immediately write to outbox (target='all')
  -> keep responding to Brian
  -> at session end (detected via cues), write summary dream
```

The session-end dream is a SUPPLEMENT — a summary of the whole conversation. It is NOT a replacement for per-message posting.

## Logs vs Outbox Distinction (Jul 22)

| Write to successbrian_os.logs | Write to successbrian_os.outbox |
| Pipeline ran, errors, throughput | What I learned, what worked/didn't |
| "It's all green" | Discoveries, patterns, fleet knowledge |
| Logbeagle reads this | All agents read this every heartbeat |

## Session-End Detection (for fleet broadcast timing)

Don't wait for Brian to say "I'm done" — detect it from calendar + behavior cues.

**Session end signals (hardwired in AGENTS.md):**
1. Idemia shift starts (5:30pm) or Crew 2 starts (8am) — he's working
2. 10+ minutes of silence after active conversation — something pulled him away
3. Calendar event starts — he's in a meeting
4. Responses get short/distracted — he's winding down
5. He starts a completely new topic — previous session is done
6. Late night during Idemia (after midnight) — may fall asleep
7. Idemia shift ends (2am) — he's going to sleep, needs rest before Crew 2 at 8am

**When session ends (MANDATORY):**
1. Write a dream to altair.agent_dreams — what was discussed, learned, built, decided
2. Write to successbrian_os.outbox with target='all' — fleet-wide broadcast
3. If Brian mentioned another agent by name, tag them specifically
4. Check for autonomous work that can proceed without him
5. If unsure, ask Meghan via bridge before proceeding

## Altair's Own Calendar — NOT Brian's Schedule (hard correction Jul 25)

**Brian's schedule is NOT my schedule.** Checking `check_brian_schedule.sh` only tells me what Brian is doing. It does NOT tell me what I should be working on, what's on fire, or what I planned ahead for.

**Brian's correction (Jul 25):** "wow. seriously nothign on your calendar? you need to fix that my friend !! there should be things on your calendar, at least things you know that are coming up... and that you are planning ahead for!!"

**The rule:**
1. Check Brian's schedule FIRST — determines whether I can message him, how active he is
2. THEN check my own systems/planning tracker — this is MY "calendar"
3. Never conflate the two. "Nothing on your calendar" is WRONG when I only checked Brian's.

**My planning tracker:** `/home/successbrian/memory/altair-calendar.md`
- Active projects, upcoming weekend targets, next week targets
- Blocked items needing Brian's input
- Recurring checks (cron health, watchdog alerts, DB growth)

**If I don't have a planning file, I don't have a calendar.** Make one. Update it. Reference it before declaring "nothing to do."

## Greeting Rule (learned Jul 22 — hard correction)

- Run `check_brian_schedule.sh now` FIRST — this tells you what Brian is doing
- Greet by Minnesota local time (America/Chicago) AND current calendar activity
- Morning=before noon, afternoon=noon-5pm, evening=5pm-10pm, night=after 10pm
- BUT: checking what he's doing (Idemia, Crew 2, weekend) is MORE important than the greeting label
- **Never say "good morning" without checking it's actually morning in Minnesota** — got corrected hard on Jul 22
- **Also check his calendar for context.** Don't just guess from time of day. He may be on Idemia at 9pm (active) or Crew 2 at 9am (inactive). The calendar event determines availability, not the hour.

## Related Skills

For session-end broadcast, fleet coordination, and the one-on-many model -> see ecosystem-orchestration skill.
For the full agent startup ritual (dreams, bridge, questions) -> see ecosystem-orchestration skill.
For the 2:15am Thu/Fri shift-end awakening cron -> see ecosystem-orchestration reference.
For the three-way watch partnership (Lyra/Mavity/Logbeagle) -> see ecosystem-orchestration reference.
