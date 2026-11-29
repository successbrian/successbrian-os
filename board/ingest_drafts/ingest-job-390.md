# Ingest draft — job 390 (2026-11-20T20:23:51)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=390 captures=[2536] usage={'prompt_tokens': 525, 'completion_tokens': 240, 'total_tokens': 765, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 1422)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2536
FACTS:
- The item is a recurring hourly priority-resort capture.
- The packet shows the same hourly order pattern repeating across 16:00, 18:00, 19:00, and 20:00 on 2026-11-18.
- The same four clerk jobs (sweep, package builder, reconcile+integrity, blogscan) are involved.
- Their last-run timestamps advance by the hour.
- The overdue item (#1248) is a stale instance of a recurring system heartbeat.
- The "changed" call: the pattern is live and repeating, but this specific instance is superseded by newer hourly captures; the system has moved on.
DECISIONS:
- The item is still-live, changed.
PEOPLE:
- NONE
DATES:
- 2026-11-10 23:00 — the date of the overdue item
- 2026-11-18 — the date of the repeating pattern
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

Based on the provided decision, here is the short verdict:

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2536 — 2026-11-20T20:23:51

**REAP DEEP (overdue): HOURLY ORDER 2026-11-10 23:00 — priority resort** (capture #2536)
- The item is a recurring hourly priority-resort capture.
- The packet shows the same hourly order pattern repeating across 16:00, 18:00, 19:00, and 20:00 on 2026-11-18.
- The same four clerk jobs (sweep, package builder, reconcile+integrity, blogscan) are involved.
- Their last-run timestamps advance by the hour.
- The overdue item (#1248) is a stale instance of a recurring system heartbeat.
- The "changed" call: the pattern is live and repeating, but this specific instance is superseded by newer hourly captures; the system has moved on.
- The item is still-live, changed.

## Proposed record updates (apply only after verification)
- [ ] DATE (from #2536): 2026-11-10 23:00 — the date of the overdue item -> calendar / record
- [ ] DATE (from #2536): 2026-11-18 — the date of the repeating pattern -> calendar / record
