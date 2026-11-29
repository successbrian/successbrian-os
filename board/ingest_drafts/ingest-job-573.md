# Ingest draft — job 573 (2026-11-22T19:15:45)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=573 captures=[2913, 2914, 2915] usage={'prompt_tokens': 233, 'completion_tokens': 44, 'total_tokens': 277, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2913
FACTS:
- gamma_ping_rollup.py — probe log_mtime:/home/successbrian/logs/gamma_ping_rollup.log returned nothing
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-22 — filed by tools/pm/program_registry_sweep.py on alpha
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 2914
FACTS:
- Tesla V100 32GB PCIe — alert line $663, move alert $50 (NONE)
- AMD Instinct MI100 32GB — alert line $750, move alert $75 (NONE)
- AMD Instinct MI25 16GB — alert line $60, move alert $15 (NONE)
- Intel Arc Pro B70 32GB — alert line $1049, move alert $150 (NONE)
- Tesla M40 24GB — no alert line, move alert $25 (NONE)
- RTX A2000 12GB (NONE)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- Tesla V100 32GB PCIe — 2026-11-22 (YES)
- AMD Instinct MI100 32GB — NONE (NO NEW INFO)
- AMD Instinct MI25 16GB — NONE (NO NEW INFO)
- Intel Arc Pro B70 32GB — 2026-11-22 (YES)
- Tesla M40 24GB — 2026-11-21 (YES)
- RTX A2000 12GB — NONE (NO NEW INFO)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 2915
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- NONE
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2913, #2914, #2915 — 2026-11-22T19:15:45

**PROGRAM REGISTRY — exceptions 2026-11-22** (capture #2913)
- gamma_ping_rollup.py — probe log_mtime:/home/successbrian/logs/gamma_ping_rollup.log returned nothing

**GPU price watch — 2026-11-22 (DealsDesk)** (capture #2914)
- Tesla V100 32GB PCIe — alert line $663, move alert $50 (NONE)
- AMD Instinct MI100 32GB — alert line $750, move alert $75 (NONE)
- AMD Instinct MI25 16GB — alert line $60, move alert $15 (NONE)
- Intel Arc Pro B70 32GB — alert line $1049, move alert $150 (NONE)
- Tesla M40 24GB — no alert line, move alert $25 (NONE)
- RTX A2000 12GB (NONE)

**Meghan heartbeat rolodex pass** (capture #2915)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #2913): 2026-11-22 — filed by tools/pm/program_registry_sweep.py on alpha -> calendar / record
- [ ] DATE (from #2914): Tesla V100 32GB PCIe — 2026-11-22 (YES) -> calendar / record
- [ ] DATE (from #2914): AMD Instinct MI100 32GB — NONE (NO NEW INFO) -> calendar / record
- [ ] DATE (from #2914): AMD Instinct MI25 16GB — NONE (NO NEW INFO) -> calendar / record
- [ ] DATE (from #2914): Intel Arc Pro B70 32GB — 2026-11-22 (YES) -> calendar / record
- [ ] DATE (from #2914): Tesla M40 24GB — 2026-11-21 (YES) -> calendar / record
- [ ] DATE (from #2914): RTX A2000 12GB — NONE (NO NEW INFO) -> calendar / record
