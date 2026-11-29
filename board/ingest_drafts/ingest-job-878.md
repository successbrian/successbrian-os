# Ingest draft — job 878 (2026-11-27T00:26:53)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=878 captures=[3474, 3475, 3476] usage={'prompt_tokens': 297, 'completion_tokens': 54, 'total_tokens': 351, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 2331)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3474
FACTS:
- archive_stale.py (NONE if none)
- build_pm_master_fragment.py (NONE if none)
- gap_watch.py (NONE if none)
- gap_watch.py (NONE if none)
- scheduler.py (NONE if none)
- plan.py (NONE if none)
- plan.py (NONE if none)
- watch.py (NONE if none)
- anythingllm-weekly-restart.service (NONE if none)
- price-intel-scanner.service (NONE if none)
- token-collector.service (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27 (NONE if none)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3475
FACTS:
- expired_count=80 (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- NONE — what is now known
DATES:
- 2026-11-27 (NONE if none)
OPEN_ITEMS:
- NONE (NONE if none)
FLAGS:
- NONE (NONE if none)

## CAPTURE 3476
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-11
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

Based on the provided information, there are no flags or decisions listed in the prompt—only a placeholder flag (#3475: NONE).

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3474, #3475, #3476 — 2026-11-27T00:26:53

**PROGRAM REGISTRY — exceptions 2026-11-27** (capture #3474)
- archive_stale.py (NONE if none)
- build_pm_master_fragment.py (NONE if none)
- gap_watch.py (NONE if none)
- gap_watch.py (NONE if none)
- scheduler.py (NONE if none)
- plan.py (NONE if none)
- plan.py (NONE if none)
- watch.py (NONE if none)
- anythingllm-weekly-restart.service (NONE if none)
- price-intel-scanner.service (NONE if none)
- token-collector.service (NONE if none)

**Spencer cycle: 80 price_intel rows past shelf life** (capture #3475)
- expired_count=80 (NONE if none)

**[agent-cycle:altair] 80 price_intel rows past shelf life** (capture #3476)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3474): 2026-11-27 (NONE if none) -> calendar / record
- [ ] PEOPLE (from #3475): NONE — what is now known -> people record
- [ ] DATE (from #3475): 2026-11-27 (NONE if none) -> calendar / record
- [ ] OPEN (from #3475): NONE (NONE if none) -> follow-up
- [ ] DATE (from #3476): 2026-11-11 -> calendar / record
