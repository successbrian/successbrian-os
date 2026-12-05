---
name: calendar-scheduling
description: Model Brian's schedule as a database — independent job systems, overrides for exceptions, effective-day views. Never conflate systems.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Calendar Scheduling

Brian's schedule is modeled in `calendar.*` schema on the `ecosystem_central` database (localhost PostgreSQL). Connect: `psql -h localhost -U successbrian -d ecosystem_central`. The core principle: **every job is an independent system. They share a calendar but never a row, a join assumption, or a holiday override.**

## Trigger conditions

- Building or modifying Brian's schedule database
- Adding a new job system to the calendar
- Handling holidays, days off, overtime shifts
- Pre-flight schedule checks at session start
- Any question about "what's on the calendar"

## Schema

```
calendar.systems        — id, name, description (one row per job)
calendar.blocks         — system_id, day_of_week (0=Sun), start_time, end_time, label, location
calendar.overrides      — system_id, override_date, start_time, end_time, cancelled, label, reason
calendar.effective_day  — view: merges blocks + overrides for next 90 days
```

**Blocks** are the default weekly rhythm. **Overrides** modify any specific date — cancel, reschedule, or add a shift where none normally exists. The effective_day view COALESCEs overrides over blocks.

## Rules (hard-won)

1. **Never conflate systems.** Crew 2 and Idemia are separate. A holiday override for one does NOT imply anything for the other. Every override is a conscious, per-system decision.
2. **"Office only" ≠ "work only."** Location is a column, not the schedule. Mon/Tue office doesn't mean Thu/Fri/Sat don't exist — they're just WFH.
3. **Overrides work three ways:** cancel (cancelled=true), modify (explicit start/end), or add (override on a day with no default block). All three are tested.
4. **Ask, don't assume.** If Brian mentions a day off for one system, do not seed overrides for another. Verify each system independently.

## Current systems

| System | Schedule |
|--------|----------|
| crew2  | Mon/Tue Office 7:30-4 (+bus), Wed OFF, Thu/Fri WFH 7:30-4, Sat WFH 7:00-3:30, Sun OFF |
| idemia | Wed/Thu 17:30-02:00, Fri 19:00-07:30 (Sat AM), Sun 02:00-14:30 |

## Querying

For pre-flight: `SELECT * FROM calendar.effective_day WHERE date = CURRENT_DATE;`
For a date range: query the view directly. For dates beyond 90 days, use the raw JOIN pattern (see references/schema.sql).

## Pitfalls

- **DO NOT** add holiday overrides for all systems at once. Each system gets its own override, only when Brian confirms it.
- **DO NOT** interpret location ("office") as schedule scope. Always ask for the full week.
- **DO NOT** assume Sunday Idemia is the same time block as weekday Idemia — it's different (2am-2:30pm vs 5:30pm-2am).
- Bus commute on office days is real time but not in the block — the label notes it, the times are the shift itself.

## Report Deadlines & Centralized Scheduling (Aug 19, 2026)

**Brian reads reports at 2:30am every Sunday. Every agent and system must know this.**
Compute that feeds those reports must be SPREAD OUT across the preceding hours/days —
never jammed at 1:30am. Certain things can run at 1:30am; report-generating jobs must
start BEFORE that so there's no compute jam at the wrong time.

**Centralized registry:** `public.schedule_registry` (ecosystem_central) is the single
source of truth for what runs when, across all 4 scheduling layers (hermes-cron,
systemd-timer, system-cron, root-cron — plus the CrewAI "paperclip" goal system in
`/etc/cron.d/paperclip`).

**Tools:**
- `python3 /home/agents/workspace/scripts/schedule_orchestrator.py ingest` — refresh registry (253 jobs)
- `python3 /home/agents/workspace/scripts/schedule_orchestrator.py audit` — weekly load histogram + jam detection

**Rules:**
1. Never schedule a new job at a "round hour" (00:00, 04:00, 08:00, 12:00, 16:00, 20:00) — already jammed (30-80 jobs/hour).
2. Heavy jobs (enrichment, scraping, agent runs) must avoid Brian's shift windows (idemia Wed/Thu 17:30-02:00, Fri 19:00-07:30, Sun 02:00-14:30; crew2 office 07:30-16:00).
3. Jobs feeding the Sunday 2:30am report must complete BEFORE 2:30am Sunday — spread them Saturday evening, not Sunday 1-2am.
4. Before adding a job, check `schedule_registry` for a free window.

**Known worst jam (Aug 19):** Sat 04:00 = 93 jobs (26 heavy/agent) — the Saturday Deliberation night cluster. Needs spreading.

## Text Capture Path (paper calendar → text → DB)

Brian uses a PAPER calendar (no Google/digital calendar). Schedule changes arrive by
TEXT to Altair, NOT by syncing a calendar service. Capture them into the DB with
`calendar_capture.py` — never leave them only in memory/daily-notes:

- `calendar_capture.py event --date YYYY-MM-DD --start HH:MM --end HH:MM --label "dentist"`  (personal appointment)
- `calendar_capture.py event --date YYYY-MM-DD --label "vacation"`                            (all-day)
- `calendar_capture.py override --system crew2|idemia --date ... [--cancelled | --start --end] --reason ...`
- `calendar_capture.py busy --days N`    (work shifts + personal events)
- `calendar_capture.py free --date ...`  (free windows for spreading compute)

Personal appointments live in `calendar.events`; work-shift exceptions in `calendar.overrides`
(UNIQUE on system_id+override_date, upsert with ON CONFLICT).

## Materialized copy + ICS/dashboard feed (Aug 24, 2026)

`calendar.*` (ecosystem_central) is canonical — the recipe. `ecosystem_central.life_calendar.events` is the
dated-events materialization consumers read (is_busy(), whats_next(), calendar.sh,
life_navigator.sh). Sync the two with:

- `python3 /home/agents/workspace/scripts/sync_calendar.py [--start YYYY-MM-DD] [--end YYYY-MM-DD]`

It reads calendar.blocks + calendar.overrides and regenerates life_calendar shifts
(idempotent). Run it after any block/override change.

**Dashboard + ICS (Google/Outlook):** `/home/successbrian/dashboard-api/`
- `GET /api/v1/calendar` (JSON, from effective_day), `/api/v1/calendar/today`
- `GET /api/v1/calendar/ics` — RFC 5545 feed (stable UIDs, VTIMEZONE America/Chicago,
  concrete VEVENTs over 366d, cancelled overrides skipped). Subscribe in Google Calendar
  (Add calendar → From URL) or Outlook (Add → From internet) with the public URL.
- ICS generator: `dashboard-api/calendar_ics.py` (pure `build_ics(blocks, overrides, events)`).
- Requires `ALTAIR_DSN` in dashboard-api/.env (memory_writer needs CONNECT on altair DB + SELECT on calendar schema).
- Public URL is a Cloudflare quick tunnel (EPHEMERAL — rotates on restart). Railway = permanent.

## Cron-parsing pitfalls (schedule_orchestrator.py)

- PEP 668 blocks `pip install croniter` on this box (externally-managed env). Use the
  minimal inline parser (parse_field/expand_cron) — do not add the dependency.
- `*/N` cron lines crash a naive `int(first_char)` guard (`int("*")` → ValueError). The
  guard must be `first[0].isdigit() or first[0] == "*"`, never `int(first[0])`.
- Overnight shifts (end_time <= start_time, e.g. Idemia 17:30→02:00) cross midnight. When
  computing free windows, split them into two same-day blocks: [start, 24:00) and [00:00, end).

See references/scheduling-orchestration.md for the registry schema, minimal cron parser,
the 5 scheduling layers on this box, and jam-detection thresholds.

## References

- `references/schema.sql` — full DDL for the calendar schema
- `references/ics-feed.md` — ICS/iCal feed recipe (concrete VEVENTs, stable UIDs, VTIMEZONE America/Chicago, overnight end-date handling, cancelled-override skip, Google/Outlook subscribe URLs)
- `references/calendar-integration-architecture.md` — booking-tool + CRM + webinar funnel integration design (TidyCal, ContactFlowCRM, LiveWebinar, appointments write path, quiet-hours ping queue, WhatsApp gap)
- `references/crew2-schedule-update-2026-09-02.md` — procedure for updating Crew 2 schedule to 7:00am-3:30pm starting 2026-09-02
