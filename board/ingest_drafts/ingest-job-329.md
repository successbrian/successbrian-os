# Ingest draft — job 329 (2026-11-20T01:54:57)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=329 captures=[2419, 2420, 2421, 2422] usage={'prompt_tokens': 649, 'completion_tokens': 169, 'total_tokens': 818, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 1339)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2419
FACTS:
- 141 enabled checks failing (96 judgment, 44 command, 1 http) (NONE if none)
DECISIONS:
- FIXED lane-1 in this dig (friction #39, project qa-spec-format-repair-20261117, regression checks 741/742 PASS) (NONE if none)
PEOPLE:
- NONE — what is now known
DATES:
- 2026-11-17 — Live re-measurement (NONE if none)
OPEN_ITEMS:
- QA failing 141 -> 135 (NONE if none)
FLAGS:
- NONE (contradiction / near-duplicate / needs a deeper look)

## CAPTURE 2420
FACTS:
- distill.py (built 2026-11-17, cron 17,47, flock, --limit 8) has processed 57 captures: 50 logged 'filed:0 parked:0', 7 in error state, ZERO learnings filed in its life.
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-17 — distill.py built
- 2026-10-25 — Brian's ruling
- 2026-11-17 21:36 CST — Muse filed the capture
OPEN_ITEMS:
- Head-of-line block due to timeouts
- Near-verbatim claim requirement
- Retry cap then park
- Shortest-first ordering
- Lower max_tokens
FLAGS:
- NONE

## CAPTURE 2421
FACTS:
- atlas.nodes task nodes: 2037 queued / 84 open / 9 active / 17 done ALL-TIME
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-17 — diagnosis verified
- 2026-10-25 — Brian's ruling
- 2026-11-12 — planner rotation ruling
- 2026-11-13 — agent-consolidation goal
OPEN_ITEMS:
- NONE
FLAGS:
- friction #45 (extends #29)

## CAPTURE 2422
FACTS:
- Sizes on alpha 2026-11-17: ~/backups/pg 124G (11 dated sets x 11G), ~/backups/restic-local 108G, ~/backups/ecosystem-offsite-staging 72G (7 sets)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-17 — sizes on alpha
- 2026-11-16/17 — .bak files swept manually
- 2026-10-25 — Brian's ruling
OPEN_ITEMS:
- How much backup history survives (needs a deeper look)
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

Based on the flags and decision provided:

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2419, #2420, #2421, #2422 — 2026-11-20T01:54:57

**Deep dig 2026-11-17: QA failing pile classified (141) + spec-format round 3 repaired** (capture #2419)
- 141 enabled checks failing (96 judgment, 44 command, 1 http) (NONE if none)
- FIXED lane-1 in this dig (friction #39, project qa-spec-format-repair-20261117, regression checks 741/742 PASS) (NONE if none)

**Deep dig 2026-11-17: distiller root cause - draft/verify contract mismatch + timeout head-of-line** (capture #2420)
- distill.py (built 2026-11-17, cron 17,47, flock, --limit 8) has processed 57 captures: 50 logged 'filed:0 parked:0', 7 in error state, ZERO learnings filed in its life.

**Deep dig 2026-11-17: claiming break verified - planner rotation ran once, nothing claims Atlas goal tasks** (capture #2421)
- atlas.nodes task nodes: 2037 queued / 84 open / 9 active / 17 done ALL-TIME

**Deep dig 2026-11-17: backup growth mapped - pg leg has no retention anywhere; staging retention verified working** (capture #2422)
- Sizes on alpha 2026-11-17: ~/backups/pg 124G (11 dated sets x 11G), ~/backups/restic-local 108G, ~/backups/ecosystem-offsite-staging 72G (7 sets)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #2419): NONE — what is now known -> people record
- [ ] DATE (from #2419): 2026-11-17 — Live re-measurement (NONE if none) -> calendar / record
- [ ] OPEN (from #2419): QA failing 141 -> 135 (NONE if none) -> follow-up
- [ ] DATE (from #2420): 2026-11-17 — distill.py built -> calendar / record
- [ ] DATE (from #2420): 2026-10-25 — Brian's ruling -> calendar / record
- [ ] DATE (from #2420): 2026-11-17 21:36 CST — Muse filed the capture -> calendar / record
- [ ] OPEN (from #2420): Head-of-line block due to timeouts -> follow-up
- [ ] OPEN (from #2420): Near-verbatim claim requirement -> follow-up
- [ ] OPEN (from #2420): Retry cap then park -> follow-up
- [ ] OPEN (from #2420): Shortest-first ordering -> follow-up
- [ ] OPEN (from #2420): Lower max_tokens -> follow-up
- [ ] DATE (from #2421): 2026-11-17 — diagnosis verified -> calendar / record
- [ ] DATE (from #2421): 2026-10-25 — Brian's ruling -> calendar / record
- [ ] DATE (from #2421): 2026-11-12 — planner rotation ruling -> calendar / record
- [ ] DATE (from #2421): 2026-11-13 — agent-consolidation goal -> calendar / record
- [ ] DATE (from #2422): 2026-11-17 — sizes on alpha -> calendar / record
- [ ] DATE (from #2422): 2026-11-16/17 — .bak files swept manually -> calendar / record
- [ ] DATE (from #2422): 2026-10-25 — Brian's ruling -> calendar / record
- [ ] OPEN (from #2422): How much backup history survives (needs a deeper look) -> follow-up
