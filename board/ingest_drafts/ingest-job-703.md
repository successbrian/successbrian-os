# Ingest draft — job 703 (2026-11-24T17:23:37)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=703 captures=[3152] usage={'prompt_tokens': 639, 'completion_tokens': 311, 'total_tokens': 950, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3152
FACTS:
- check 799 last_run 2026-11-24 02:42:03-06 fail (NONE)
DECISIONS:
- NONE
PEOPLE:
- Muse — filed the capture (NONE)
- Spencer — cycle #938 (NONE)
DATES:
- 2026-11-24 02:45 CST — Spencer cycle start (2026-11-24 02:45 CST)
- 2026-11-24 02:42:03-06 — check 799 last run (2026-11-24 02:42:03-06)
- 2026-11-24 02:30:04-06 — snapshot generated_at (2026-11-24 02:30:04-06)
- 2026-10-25 — oldest_date (2026-10-25)
OPEN_ITEMS:
- Two structural defects: snapshot pm_steps_queued=821 vs live 837 (+16 in ~15m) and qa_failing snapshot 123 vs live 124 (NONE)
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3152 — 2026-11-24T17:23:37

**QA 799 dashboard-headlines-true flaps: self-referential count + stale-snapshot vs live queue** (capture #3152)
- check 799 last_run 2026-11-24 02:42:03-06 fail (NONE)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #3152): Muse — filed the capture (NONE) -> people record
- [ ] PEOPLE (from #3152): Spencer — cycle #938 (NONE) -> people record
- [ ] DATE (from #3152): 2026-11-24 02:45 CST — Spencer cycle start (2026-11-24 02:45 CST) -> calendar / record
- [ ] DATE (from #3152): 2026-11-24 02:42:03-06 — check 799 last run (2026-11-24 02:42:03-06) -> calendar / record
- [ ] DATE (from #3152): 2026-11-24 02:30:04-06 — snapshot generated_at (2026-11-24 02:30:04-06) -> calendar / record
- [ ] DATE (from #3152): 2026-10-25 — oldest_date (2026-10-25) -> calendar / record
- [ ] OPEN (from #3152): Two structural defects: snapshot pm_steps_queued=821 vs live 837 (+16 in ~15m) and qa_failing snapshot 123 vs live 124 (NONE) -> follow-up
