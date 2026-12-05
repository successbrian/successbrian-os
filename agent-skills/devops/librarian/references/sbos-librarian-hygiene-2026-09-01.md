# SBOS Librarian Hygiene — 2026-09-01

## What changed in this session

- Removed redundant 3x daily outbox sweep tasks from SBOS
- Retained 4 cleanup tasks under SBOS control: orphan docs, .md scatter, AnythingLLM DB health, DB drift
- Added SBOS tasks for the existing 6:05am and 5pm system knowledge syncs, marking them as SBOS-controlled
- Confirmed `altair-librarian-loop` is dead and paused since 2026-07-20; no restoration planned

## Outbox sweep cadence

- Morning sweep — 6:20am CT
- Midday sweep — 12:30pm CT
- Evening sweep — 6:20pm CT

## Why SBOS control instead of a 30-minute loop

The original `altair-librarian-loop` cron was paused on 2026-07-20 and never recovered. The Hermes cron list shows no active 30-minute librarian job today; the closest live jobs are deepnight shift jobs and a separate DealsDesk 2-hour system cron, not outbox delivery.

Outbox state on 2026-09-01 showed 180 pending messages and an average delivery age of ~45 hours, confirming the loop had not been delivering automatically.

3x daily SBOS-controlled sweeps were introduced as reliable replacements, with timing chosen to avoid known heavy windows.

## Timing rationale

Cron audit on 2026-09-01 found 2,660 cron executions/day, with blanket congestion from `*/2`, `*/5`, `*/10`, `*/15`, and `*/30` intervals. The highest-pressure minutes were `:00` and `:30`, which already carried heavy outreach, knowledge sync, and pipeline work.

Chosen slots:
- 6:20am — after the 6:05am system knowledge sync, before the 8am outreach rush
- 12:30pm — after the 11am outreach send, before the 2pm public surplus scrape
- 6:20pm — after the 5pm system knowledge sync, during the evening lull

Weekly cleanup tasks were placed outside weekday congestion:
- .md scatter detection — 2:00am CT during deepnight lull
- Workspace hygiene — Saturday 9:00am
- AnythingLLM DB health — Sunday 8:00am
- DB-vs-AnythingLLM drift — Sunday 10:30am

## SBOS central-control intent

Brian’s direction was that SBOS should centrally control librarian scheduling and cleanup cadence. The 3x daily sweeps and 4 weekly cleanup tasks are tracked in SBOS under goal 22 / project 16, so the dashboard is the source of truth for what librarian work is scheduled and whether it is running.

## Active SBOS Tasks

| Task ID | Task | Cadence | Priority |
|---------|------|---------|----------|
| 6634 | Morning knowledge sync — 6:05am CT | Daily 6:05am CT | high |
| 6635 | Evening knowledge sync — 5:00pm CT | Daily 5:00pm CT | high |
| 6631 | .md scatter detection and cleanup | Daily 2:00am CT | medium |
| 6630 | Workspace hygiene check — orphan docs + broken links | Weekly Sat 9:00am CT | medium |
| 6632 | AnythingLLM DB health check — size + optimization | Weekly Sun 8:00am CT | medium |
| 6633 | Cross-reference DB vs AnythingLLM drift check | Weekly Sun 10:30am CT | low |

## Cron Timing Constraints

When scheduling new librarian tasks:
- Avoid :00 and :30 minutes when possible (high congestion from */2, */5, */10, */15, */30 crons)
- Avoid 6:05am and 5:00pm (system knowledge sync crons)
- Avoid 8am-11am (outreach campaign sends)
- Prefer offsets: :20, :30 after major system events

## Filesystem Cleanliness Rule

Once research/reference content is staged in an AnythingLLM workspace, remove the original top-level copies. Duplicate `.md` files scattered across `/home/successbrian/` are drift. The AnythingLLM workspace is the canonical store.

Brian's mandate: "stop using md files. build your knowledge into anythingllm and databases."

## Evening Sweep Results (18:20 CT / 23:20 UTC)

- **Outbox processed:** 35 messages
- **Agent dreams:** 4 (real-estate-lead training, DealsDesk grading shifts, altair opportunity mining)
- **Log events:** 1,671 (dealsdesk: 34 info + 24 warn; lyra: 1,564 info + 47 warn; task-dispatcher: 1 error + 1 info)
- **Errors/warnings:** 1 (task-dispatcher JSON parse error at 08:40 UTC)

### Anomalies
1. **task-dispatcher JSON error** — `Extra data: line 1 column 4 (char 3)` at 08:40 UTC. Single occurrence. Monitor if dispatches start failing.
2. **Lyra fix rate declining** — Cycles 17-19 showed 6-11 issues with 0 fixes. Volume is high but fix rate lagging. Head start: issues are being detected; next step is closing them.
3. **Outbox cleared** — 35 → 0. Race-condition re-check returned clean.

### Knowledge File
- Written: `ecosystem-knowledge-2026-09-01-evening.md` (33,730 chars, 921 lines)
- Morning counterpart: `ecosystem-knowledge-2026-09-01.md` (06:24 UTC)
