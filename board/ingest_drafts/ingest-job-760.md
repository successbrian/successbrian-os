# Ingest draft — job 760 (2026-11-25T08:08:20)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=760 captures=[3273] usage={'prompt_tokens': 797, 'completion_tokens': 301, 'total_tokens': 1098, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3273
FACTS:
- FLOWING iff >=1 judgment step done in 24h AND 0 judgment steps failed in 24h with result->>'why' LIKE 'missing output keys%' (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- Morpheus — what is now known (NONE if none)
- Altair — what is now known (NONE if none)
- Brian — what is now known (NONE if none)
DATES:
- 2026-11-25 05:34 — pm_steps id 12095 (NONE if none)
- 2026-11-24 22:46 — pm_steps id 11960 (NONE if none)
- 2026-11-13 — morpheus_worker.py dialect_test (NONE if none)
- 2026-10-25 — Muse filed the capture (NONE if none)
- 2026-11-11 — Brian's order for the 20-minute self-check (NONE if none)
OPEN_ITEMS:
- Validator lives in tools/pm/morpheus_worker.py (line ~193) and tools/pm/sonic_worker.py (line ~133) — both workers need any fix (NONE if none)
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3273 — 2026-11-25T08:08:20

**Spencer cycle #1021: QA 637 judgment-pipeline-flowing newly failing — 2 dialect misses, pipeline otherwise flowing** (capture #3273)
- FLOWING iff >=1 judgment step done in 24h AND 0 judgment steps failed in 24h with result->>'why' LIKE 'missing output keys%' (NONE if none)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #3273): Morpheus — what is now known (NONE if none) -> people record
- [ ] PEOPLE (from #3273): Altair — what is now known (NONE if none) -> people record
- [ ] PEOPLE (from #3273): Brian — what is now known (NONE if none) -> people record
- [ ] DATE (from #3273): 2026-11-25 05:34 — pm_steps id 12095 (NONE if none) -> calendar / record
- [ ] DATE (from #3273): 2026-11-24 22:46 — pm_steps id 11960 (NONE if none) -> calendar / record
- [ ] DATE (from #3273): 2026-11-13 — morpheus_worker.py dialect_test (NONE if none) -> calendar / record
- [ ] DATE (from #3273): 2026-10-25 — Muse filed the capture (NONE if none) -> calendar / record
- [ ] DATE (from #3273): 2026-11-11 — Brian's order for the 20-minute self-check (NONE if none) -> calendar / record
- [ ] OPEN (from #3273): Validator lives in tools/pm/morpheus_worker.py (line ~193) and tools/pm/sonic_worker.py (line ~133) — both workers need any fix (NONE if none) -> follow-up
