# Ingest draft — job 758 (2026-11-25T07:45:15)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=758 captures=[3270, 3271] usage={'prompt_tokens': 558, 'completion_tokens': 177, 'total_tokens': 735, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 2081)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3270
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-18 10:21:43.927249-06:00 — last write
- 2026-11-17 — diagnosis date
- 2026-10-31 — decisions froze
- 2026-11-02 — learnings date
OPEN_ITEMS:
- NONE
FLAGS:
- needs a deeper look (distillation pipe is broken)

## CAPTURE 3271
FACTS:
- pm_steps_queued (off by 1) (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- Muse — filed the capture (NONE if none)
DATES:
- 2026-11-25 07:28 CST — filed by Muse (NONE if none)
- 2026-11-25 07:26 CST — diagnosis time (NONE if none)
- 2026-11-25 07:00:04 — snapshot generation time (NONE if none)
- 2026-10-25 — oldest match time (NONE if none)
OPEN_ITEMS:
- pm_steps_queued race condition (NONE if none)
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

Based on the limited information provided (only one flag with no actual capture text), here's my assessment:

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3270, #3271 — 2026-11-25T07:45:15

**FRESHNESS ALARM: altair.brian_decisions stale — last write 2026-11-18 10:21:43.927249-06:00 (165h ago)** (capture #3270)

**QA 799 dashboard-headlines-true: root cause is a snapshot-vs-live race on pm_steps_queued (off by 1)** (capture #3271)
- pm_steps_queued (off by 1) (NONE if none)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3270): 2026-11-18 10:21:43.927249-06:00 — last write -> calendar / record
- [ ] DATE (from #3270): 2026-11-17 — diagnosis date -> calendar / record
- [ ] DATE (from #3270): 2026-10-31 — decisions froze -> calendar / record
- [ ] DATE (from #3270): 2026-11-02 — learnings date -> calendar / record
- [ ] PEOPLE (from #3271): Muse — filed the capture (NONE if none) -> people record
- [ ] DATE (from #3271): 2026-11-25 07:28 CST — filed by Muse (NONE if none) -> calendar / record
- [ ] DATE (from #3271): 2026-11-25 07:26 CST — diagnosis time (NONE if none) -> calendar / record
- [ ] DATE (from #3271): 2026-11-25 07:00:04 — snapshot generation time (NONE if none) -> calendar / record
- [ ] DATE (from #3271): 2026-10-25 — oldest match time (NONE if none) -> calendar / record
- [ ] OPEN (from #3271): pm_steps_queued race condition (NONE if none) -> follow-up
