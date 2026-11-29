# Ingest draft — job 520 (2026-11-22T08:23:23)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=520 captures=[2812, 2813] usage={'prompt_tokens': 745, 'completion_tokens': 128, 'total_tokens': 873, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2812
FACTS:
- golden_eval.py — probe log_mtime:/home/successbrian/logs/golden-eval.log returned nothing
- gamma_ping_rollup.py — probe log_mtime:/home/successbrian/logs/gamma_ping_rollup.log returned nothing
- govdeals-scout.service — probe service_exit:govdeals-scout.service returned nothing
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-21 — filed by tools/pm/program_registry_sweep.py on alpha
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 2813
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-21 — judgement for order hour
- 2026-11-15 — DO THIS ONE FIRST
- 2026-10-21 — priority stack
OPEN_ITEMS:
- [pm_step#62] Brian to rule: fragment-pipeline pilot — pick one source family for the end-to-end build (design in AnythingLLM workspace fragment-pipeline)
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2812, #2813 — 2026-11-22T08:23:23

**PROGRAM REGISTRY — exceptions 2026-11-21** (capture #2812)
- golden_eval.py — probe log_mtime:/home/successbrian/logs/golden-eval.log returned nothing
- gamma_ping_rollup.py — probe log_mtime:/home/successbrian/logs/gamma_ping_rollup.log returned nothing
- govdeals-scout.service — probe service_exit:govdeals-scout.service returned nothing

**FIRST NEXT 2026-11-21 — DO THIS ONE FIRST: FIRST NEXT 2026-11-15 — DO THIS ONE FIRST: Drive Sat Sep 26 Crew2 12hr blast (7a** (capture #2813)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #2812): 2026-11-21 — filed by tools/pm/program_registry_sweep.py on alpha -> calendar / record
- [ ] DATE (from #2813): 2026-11-21 — judgement for order hour -> calendar / record
- [ ] DATE (from #2813): 2026-11-15 — DO THIS ONE FIRST -> calendar / record
- [ ] DATE (from #2813): 2026-10-21 — priority stack -> calendar / record
- [ ] OPEN (from #2813): [pm_step#62] Brian to rule: fragment-pipeline pilot — pick one source family for the end-to-end build (design in AnythingLLM workspace fragment-pipeline) -> follow-up
