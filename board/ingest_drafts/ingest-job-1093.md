# Ingest draft — job 1093 (2026-11-29T10:18:06)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=1093 captures=[3805, 3806, 3807] usage={'prompt_tokens': 447, 'completion_tokens': 79, 'total_tokens': 526, 'model': 'penny'}
GAMMA: gamma verdict not landed within 600s (bus event 2850 dispatched; draft proceeds without it)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3805
FACTS:
- V4 Pro balance: hBc0.01 (unavailable, checked 09:07 CT today — confirmed stale as of 2026-11-27 when depleted)
DECISIONS:
- DT-TUI-001 (open)
- INFRA-20260916 (open)
PEOPLE:
- NONE
DATES:
- 2026-11-29 (Enrichment-People Daily Huddle)
- 2026-11-27 (V4 Pro depleted)
OPEN_ITEMS:
- V4 Pro exhausted (monitor cannot restart)
- msv-firefox@5-7 unit files missing (monitor cannot restart)
- no free-model fallback configured for enrichment
FLAGS:
- NONE

## CAPTURE 3806
FACTS:
- TELL FIRES: crunch spread 4th consecutive widening week
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-29 (Sunday)
- 2026-11-27 (closes)
- 2026-11-28 (OCPI and OTPI)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3807
FACTS:
- CCIR Nov 28 print https://ccir.io/rates (NONE)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-29 (09:54 CST) (NONE)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3805, #3806, #3807 — 2026-11-29T10:18:06

**Enrichment-People Daily Huddle 2026-11-29: zero enrichments, V4 Pro exhausted, msv-firefox@5-7 unit files missing** (capture #3805)
- V4 Pro balance: hBc0.01 (unavailable, checked 09:07 CT today — confirmed stale as of 2026-11-27 when depleted)
- DT-TUI-001 (open)
- INFRA-20260916 (open)

**AI Bubble daily check 2026-11-29: crunch-spread tell FIRES at 4 widening weeks** (capture #3806)
- TELL FIRES: crunch spread 4th consecutive widening week

**AI Bubble 2026-11-29: source URLs for capture #3806** (capture #3807)
- CCIR Nov 28 print https://ccir.io/rates (NONE)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3805): 2026-11-29 (Enrichment-People Daily Huddle) -> calendar / record
- [ ] DATE (from #3805): 2026-11-27 (V4 Pro depleted) -> calendar / record
- [ ] OPEN (from #3805): V4 Pro exhausted (monitor cannot restart) -> follow-up
- [ ] OPEN (from #3805): msv-firefox@5-7 unit files missing (monitor cannot restart) -> follow-up
- [ ] OPEN (from #3805): no free-model fallback configured for enrichment -> follow-up
- [ ] DATE (from #3806): 2026-11-29 (Sunday) -> calendar / record
- [ ] DATE (from #3806): 2026-11-27 (closes) -> calendar / record
- [ ] DATE (from #3806): 2026-11-28 (OCPI and OTPI) -> calendar / record
- [ ] DATE (from #3807): 2026-11-29 (09:54 CST) (NONE) -> calendar / record
