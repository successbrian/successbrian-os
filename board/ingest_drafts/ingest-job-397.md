# Ingest draft — job 397 (2026-11-20T22:37:25)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=397 captures=[2552] usage={'prompt_tokens': 459, 'completion_tokens': 202, 'total_tokens': 661, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2552
FACTS:
- The packet shows this is a recurring hourly priority-resort capture, not a one-off task.
- The most recent instance (#2544) shows the resort ran at 23:00 with a deterministic fallback (Sonic timed out).
- The prior deep pass (#2536) already judged this class "still-live, changed."
- The overdue flag on #1363 is an artifact of the recurring schedule, not a stale item.
- The resort logic is actively evolving (sonic-adjusted vs. deterministic ordering) and needs continued supervision.
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-11 13:00 — priority resort
- 2026-11-12 19:56 CST — Brian's ruling
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2552 — 2026-11-20T22:37:25

**REAP DEEP (overdue): HOURLY ORDER 2026-11-11 13:00 — priority resort** (capture #2552)
- The packet shows this is a recurring hourly priority-resort capture, not a one-off task.
- The most recent instance (#2544) shows the resort ran at 23:00 with a deterministic fallback (Sonic timed out).
- The prior deep pass (#2536) already judged this class "still-live, changed."
- The overdue flag on #1363 is an artifact of the recurring schedule, not a stale item.
- The resort logic is actively evolving (sonic-adjusted vs. deterministic ordering) and needs continued supervision.

## Proposed record updates (apply only after verification)
- [ ] DATE (from #2552): 2026-11-11 13:00 — priority resort -> calendar / record
- [ ] DATE (from #2552): 2026-11-12 19:56 CST — Brian's ruling -> calendar / record
