# Ingest draft — job 1081 (2026-11-29T07:57:55)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=1081 captures=[3766, 3767, 3768] usage={'prompt_tokens': 668, 'completion_tokens': 263, 'total_tokens': 931, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 2832)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3766
FACTS:
- Capacity: 128GB (2×64GB)
- Speed: DDR5-5600 (PC5-44800)
- Form Factor: 262-pin SO-DIMM
- Model: CT2K64G56C46S5
- Brand: Crucial
- Condition: Open box, tested and fully working.
DECISIONS:
- PRICE : $1680 Shipped (NONE if none)
PEOPLE:
- NONE
DATES:
- 2026-10-27 (checked via bridge_poller)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3767
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-10-27 — checked via bridge_poller
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3768
FACTS:
- cron_target — people_unified.people (NONE if none)
- cron_target_exists — false (NONE if none)
- actual_people_table — public.people (NONE if none)
- actual_people_count — 3.5M (COUNT timeouts at 15s) (NONE if none)
- people_people_count — 36 (NONE if none)
- people_people_phone_missing — 28 (NONE if none)
- v4pro_exhausted_since — 2026-11-29 03:07 CDT (NONE if none)
- ollama_available — true (NONE if none)
- ollama_model — qwen2.5:7b (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-29T07:40:53-06:00 — filed by altair via atlas_manage (NONE if none)
- 2026-11-29T12:00:00-06:00 — timestamp (NONE if none)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

Based on the provided decision flag (capture #3766: PRICE: $1680 Shipped), here's the short verdict:

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3766, #3767, #3768 — 2026-11-29T07:57:55

**Miniflux: FS : Crucial 128GB 2 x 64GB DDR5 RAM 5600MHz Laptop Memory 5600 SODIMM CT2K64G56C46S5** (capture #3766)
- Capacity: 128GB (2×64GB)
- Speed: DDR5-5600 (PC5-44800)
- Form Factor: 262-pin SO-DIMM
- Model: CT2K64G56C46S5
- Brand: Crucial
- Condition: Open box, tested and fully working.
- PRICE : $1680 Shipped (NONE if none)

**Miniflux: AI agents can already move money — who is accountable when they get it wrong?** (capture #3767)

**Enrichment-People Pipeline CRITICAL - Schema Mismatch + V4 Pro Exhausted** (capture #3768)
- cron_target — people_unified.people (NONE if none)
- cron_target_exists — false (NONE if none)
- actual_people_table — public.people (NONE if none)
- actual_people_count — 3.5M (COUNT timeouts at 15s) (NONE if none)
- people_people_count — 36 (NONE if none)
- people_people_phone_missing — 28 (NONE if none)
- v4pro_exhausted_since — 2026-11-29 03:07 CDT (NONE if none)
- ollama_available — true (NONE if none)
- ollama_model — qwen2.5:7b (NONE if none)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3766): 2026-10-27 (checked via bridge_poller) -> calendar / record
- [ ] DATE (from #3767): 2026-10-27 — checked via bridge_poller -> calendar / record
- [ ] DATE (from #3768): 2026-11-29T07:40:53-06:00 — filed by altair via atlas_manage (NONE if none) -> calendar / record
- [ ] DATE (from #3768): 2026-11-29T12:00:00-06:00 — timestamp (NONE if none) -> calendar / record
