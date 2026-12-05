---
name: brian-life-calendar
description: Use when reading or writing Brian's life calendar events.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Brian Life Calendar

## Source of truth
`ecosystem_central.life_calendar.events` (owner `successbrian`, no sudo).
Connection: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central`
- `life_calendar.events` — one-off + shift rows.
- `life_calendar.jobs` — referenced by `events.job_id` (FK).
- `life_calendar.current_status` — busy/free view used by `calendar.sh is-available`.

## Read helpers (mandatory pre-flight at session start — AGENTS.md)
`bash /home/agents/workspace/scripts/check_brian_schedule.sh [now|today|tomorrow|week|YYYY-MM-DD]`
This wraps `calendar.sh` and is the single source of truth for schedule awareness. `calendar.sh` supports: `today`, `tomorrow`, `week`, `now`, `is-available`, `YYYY-MM-DD`.

## Schema (events)
`id`, `title` (not null), `description`, `event_type` (default `'personal'`), `job_id`, `start_at` (timestamptz, not null), `end_at` (timestamptz), `all_day` (bool), `location`, `timezone` (default `'America/Chicago'`), `recurring` (bool), `recurring_pattern`, `recurring_end` (date), `notes`, `created_at`.

## Canonical shift facts (verified with Brian 2026-08-24 — NEVER "fix")
Four Idemia shifts/week:
- Wed 17:30–02:00 (Thu AM)
- Thu 17:30–02:00 (Fri AM)
- Fri 19:00–07:30 (Sat AM)
- Sun 02:00–14:30

Saturday morning overlap (07:00–07:30) is BY DESIGN — Brian logs out of Idemia into Crew 2 at the same desk at 07:00 and gets Idemia credit through 07:30. The DB is correct; never "fix" it.
Crew 2 shifts run Mon–Fri 07:00–15:30 (some in-office, some WFH/remote).

## event_type → emoji (from calendar.sh format_line)
`shift` 🟢 · `appointment` 🏥 · `convention` 🤖 · `holiday` 🎉 · `milestone` 🎯 · `personal` 📌 · `payday` 💰

## Pitfalls
- Column is `start_at`/`end_at`, NOT `starts_at`/`ends_at`. Querying `starts_at` errors with a HINT pointing to `events.start_at`.
- Shifts are materialized as individual NON-recurring rows (one row per date), NOT `recurring=true`. The `calendar.sh` query only evaluates `recurring` for the specific pattern `monthly:3rd tue` (the VA appointment). A weekly recurring row will NOT be picked up by the existing query logic — materialize one row per date instead.
- DST: insert with an explicit timezone string, e.g. `'2026-09-23 19:00 America/Chicago'` (column is timestamptz so Postgres computes -05 CDT vs -06 CST across the Nov boundary). Do NOT hardcode `-05`/`-06` offsets.
- Check for existing rows BEFORE inserting (`WHERE title ILIKE '%<show>%'`) to avoid duplicates.
- Adding a weekly TV season: write a multi-row `VALUES` .sql file, `psql -f`, verify with a SELECT, then `rm` the temp file.

## TV air-time conventions (for recurring shows on Brian's calendar)
- Survivor (CBS): Wednesdays, 8/7c = `19:00–20:30` America/Chicago (90-minute episodes since S45). Fall seasons run ~13 episodes: premiere late Sept, finale mid-Dec, no Thanksgiving skip week in recent seasons. Air time overlaps the Wed Idemia shift (17:30–02:00).
- Future unaired episodes are often NOT yet published anywhere (Wikipedia only lists aired dates). Project consecutive-week dates and mark `notes='Expected (Wed)'`; flag the finale as an estimate and offer to correct once CBS confirms.

## Verification after any write
`SELECT title, start_at::date, to_char(start_at,'HH24:MI'), to_char(end_at,'HH24:MI'), notes FROM life_calendar.events WHERE title ILIKE '%<show>%' ORDER BY start_at;` and confirm row count.
