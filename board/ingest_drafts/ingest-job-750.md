# Ingest draft — job 750 (2026-11-25T02:54:27)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=750 captures=[3255] usage={'prompt_tokens': 576, 'completion_tokens': 227, 'total_tokens': 803, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3255
FACTS:
- pm_project_qa_runs check 799: fail 23:12:26, fail 00:12:05, pass 01:12:03, fail 02:13:40 (2026-11-24/25)
- pm_steps qa-fail-sbos-program-registry-dashboard-headlines-true status done, created 2026-11-23 19:11:20
DECISIONS:
- NONE
PEOPLE:
- Muse — filed by
- NONE
DATES:
- 2026-11-25 — date of capture
- 2026-11-24/25 — date of check 799 failures
- 2026-11-23 — date of qa-fail-sbos-program-registry-dashboard-headlines-true creation
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3255 — 2026-11-25T02:54:27

**QA repair steps never re-file after first closure (on_fail / add_step ON CONFLICT DO NOTHING)** (capture #3255)
- pm_project_qa_runs check 799: fail 23:12:26, fail 00:12:05, pass 01:12:03, fail 02:13:40 (2026-11-24/25)
- pm_steps qa-fail-sbos-program-registry-dashboard-headlines-true status done, created 2026-11-23 19:11:20

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #3255): Muse — filed by -> people record
- [ ] DATE (from #3255): 2026-11-25 — date of capture -> calendar / record
- [ ] DATE (from #3255): 2026-11-24/25 — date of check 799 failures -> calendar / record
- [ ] DATE (from #3255): 2026-11-23 — date of qa-fail-sbos-program-registry-dashboard-headlines-true creation -> calendar / record
